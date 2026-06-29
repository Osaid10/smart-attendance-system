"""Camera auto-discovery for IMOU / Dahua-compatible IP cameras.

The camera moves between networks but its credentials don't change. This module
finds it on whatever LAN the AI service is currently attached to so we never
have to edit ``.env`` after a move.

Discovery cascade:

1. **Cached IP** — last-known good IP from ``data/camera_state.json``. Hit on
   nearly every reconnect after the very first scan.
2. **ONVIF WS-Discovery** — multicast UDP probe on ``239.255.255.250:3702``.
   IMOU cameras expose ONVIF and respond to this within ~3 seconds.
3. **Subnet scan** — derive the local ``/24`` from this host's primary IPv4 and
   parallel-probe TCP 554 (RTSP) on every address. Each candidate is then
   validated with a real ``cv2.VideoCapture`` open using the stored credentials,
   so we never commit to "some random RTSP device on the LAN".

Anything we commit to is persisted to ``camera_state.json`` so the next run
goes straight back to the cache step.

The configured RTSP credentials and path live in ``.env`` (``CAMERA_USERNAME``,
``CAMERA_PASSWORD``, ``CAMERA_RTSP_PATH``). The IP itself is discovered, never
hard-coded — although a ``CAMERA_IP`` env var is still honoured as an explicit
override for debugging.
"""
from __future__ import annotations

import os
import json
import socket
import logging
import threading
import ipaddress
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, asdict, field
from typing import List, Optional, Dict
from urllib.parse import quote, urlparse

import cv2

logger = logging.getLogger(__name__)

# Where we persist the last-known camera IP between restarts. Volatile state,
# rebuilt on demand — separate from ``.env`` so the user never has to edit it.
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_DATA_DIR = os.path.join(_BASE_DIR, "data")
STATE_PATH = os.path.join(_DATA_DIR, "camera_state.json")

# RTSP probe parameters
RTSP_PORT = 554
TCP_PROBE_TIMEOUT = 0.4    # per-host TCP connect timeout for the subnet sweep
RTSP_OPEN_TIMEOUT_MS = 15000  # how long OpenCV waits to negotiate RTSP (15s for slow networks)
SCAN_WORKERS = 64

# ONVIF WS-Discovery wait (longer = more cameras find us, but slower)
ONVIF_TIMEOUT_SEC = 3.5


@dataclass
class CameraCandidate:
    """A camera the discovery flow believes might be the target."""
    ip: str
    source: str            # "env_override" | "cache" | "onvif" | "subnet_scan" | "manual"
    rtsp_url: Optional[str] = None
    onvif_xaddrs: List[str] = field(default_factory=list)
    onvif_types: List[str] = field(default_factory=list)
    validated: bool = False  # we successfully opened RTSP with the stored creds
    width: Optional[int] = None
    height: Optional[int] = None


# =============================================================================
# Persistent state
# =============================================================================

_state_lock = threading.Lock()


def _load_state() -> Dict:
    try:
        with open(STATE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def _save_state(state: Dict) -> None:
    try:
        os.makedirs(_DATA_DIR, exist_ok=True)
        with open(STATE_PATH, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)
    except Exception as e:
        logger.warning(f"Could not persist camera state: {e}")


def get_state() -> Dict:
    """Return the persisted camera state (read-only copy)."""
    with _state_lock:
        return dict(_load_state())


def remember_ip(ip: str, source: str) -> None:
    """Mark ``ip`` as the last-known good camera IP."""
    with _state_lock:
        state = _load_state()
        state["last_ip"] = ip
        state["last_source"] = source
        state["last_success_ts"] = time.time()
        _save_state(state)


def forget_ip() -> None:
    with _state_lock:
        state = _load_state()
        state.pop("last_ip", None)
        state.pop("last_success_ts", None)
        _save_state(state)


# =============================================================================
# Credentials & URL building
# =============================================================================

def get_credentials() -> Dict[str, str]:
    """Read RTSP credentials + path template from env. These stay constant
    across network moves — only the IP is dynamic."""
    return {
        "username": os.getenv("CAMERA_USERNAME", "admin"),
        "password": os.getenv("CAMERA_PASSWORD", ""),
        "path": os.getenv("CAMERA_RTSP_PATH", "cam/realmonitor?channel=1&subtype=0"),
        "port": os.getenv("CAMERA_RTSP_PORT", "554"),
    }


def build_rtsp_url(ip: str) -> Optional[str]:
    """Build an RTSP URL for ``ip`` using the stored credentials."""
    creds = get_credentials()
    if not creds["password"]:
        return None
    return (
        f"rtsp://{quote(creds['username'])}:{quote(creds['password'])}"
        f"@{ip}:{creds['port']}/{creds['path']}"
    )


# =============================================================================
# Validation — confirm an RTSP URL actually opens with our credentials
# =============================================================================

def _validate_rtsp(rtsp_url: str, attempts: int = 1) -> Optional[Dict[str, int]]:
    """Open the RTSP URL just long enough to confirm it streams.

    OpenCV's CAP_PROP_OPEN_TIMEOUT_MSEC is ignored on Windows + FFmpeg (it
    falls back to a 30-second default), so we enforce our own wall-clock
    timeout by running the open+read on a worker thread and giving up if it
    doesn't finish in time. The worker is daemonised; a genuinely stuck
    ffmpeg thread will be reaped when the process exits.
    """
    deadline_sec = (RTSP_OPEN_TIMEOUT_MS / 1000.0) + 2.0  # small grace margin

    def _do_open() -> Optional[Dict[str, int]]:
        cap = cv2.VideoCapture(rtsp_url, cv2.CAP_FFMPEG)
        try:
            cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, RTSP_OPEN_TIMEOUT_MS)
            cap.set(cv2.CAP_PROP_READ_TIMEOUT_MSEC, RTSP_OPEN_TIMEOUT_MS)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            if not cap.isOpened():
                return None
            ok, frame = cap.read()
            if not ok or frame is None:
                return None
            h, w = frame.shape[:2]
            return {"width": int(w), "height": int(h)}
        finally:
            try:
                cap.release()
            except Exception:
                pass

    for _ in range(attempts):
        # IMPORTANT: don't use `with ThreadPoolExecutor(...)` here — __exit__
        # calls shutdown(wait=True) which re-blocks for the full 30s if the
        # worker is stuck inside OpenCV. Manage the pool manually and release
        # it with wait=False so we return in bounded time.
        pool = ThreadPoolExecutor(max_workers=1)
        try:
            fut = pool.submit(_do_open)
            try:
                result = fut.result(timeout=deadline_sec)
            except Exception:
                result = None
            if result is not None:
                return result
        finally:
            pool.shutdown(wait=False)
    return None


# =============================================================================
# 1. Cache (last-known IP)
# =============================================================================

def _try_cache() -> Optional[CameraCandidate]:
    last = get_state().get("last_ip")
    if not last:
        return None
    url = build_rtsp_url(last)
    if not url:
        return None
    info = _validate_rtsp(url)
    if not info:
        logger.info(f"Cached IP {last} no longer responds — moving to active discovery")
        return None
    return CameraCandidate(
        ip=last, source="cache", rtsp_url=url, validated=True,
        width=info["width"], height=info["height"],
    )


# =============================================================================
# 2. ONVIF WS-Discovery
# =============================================================================

def _onvif_scan() -> List[CameraCandidate]:
    """Run ONVIF WS-Discovery on the LAN. Returns one candidate per camera that
    responds. RTSP not yet validated — caller decides which to validate.
    """
    try:
        from wsdiscovery.discovery import ThreadedWSDiscovery as WSDiscovery
    except ImportError:
        logger.warning("WSDiscovery package not installed — skipping ONVIF probe")
        return []

    out: List[CameraCandidate] = []
    wsd = None
    try:
        wsd = WSDiscovery()
        wsd.start()
        services = wsd.searchServices(timeout=ONVIF_TIMEOUT_SEC)
        seen_ips: set = set()
        for svc in services:
            xaddrs = list(svc.getXAddrs())
            types = [str(t) for t in svc.getTypes()]
            for xa in xaddrs:
                try:
                    parsed = urlparse(xa)
                    host = parsed.hostname
                except Exception:
                    continue
                if not host or host in seen_ips:
                    continue
                seen_ips.add(host)
                out.append(CameraCandidate(
                    ip=host,
                    source="onvif",
                    onvif_xaddrs=xaddrs,
                    onvif_types=types,
                ))
                break  # one candidate per service, prefer first xaddr
    except Exception as e:
        logger.warning(f"ONVIF discovery failed: {e}")
    finally:
        if wsd is not None:
            try:
                wsd.stop()
            except Exception:
                pass
    return out


# =============================================================================
# 3. Subnet scan (RTSP probe of every host on the local /24)
# =============================================================================

def _local_subnet_hosts() -> List[str]:
    """Return every host IP in this machine's primary /24 subnet (excluding
    self, .0, .255)."""
    try:
        # UDP "connect" trick: never sends a packet, but populates getsockname()
        # with the IP that would be used to reach the public-ish address.
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
        finally:
            s.close()
    except Exception:
        try:
            local_ip = socket.gethostbyname(socket.gethostname())
        except Exception:
            return []

    try:
        net = ipaddress.IPv4Network(f"{local_ip}/24", strict=False)
    except Exception:
        return []

    self_ip = local_ip
    return [str(ip) for ip in net.hosts() if str(ip) != self_ip]


def _tcp_probe(ip: str, port: int = RTSP_PORT, timeout: float = TCP_PROBE_TIMEOUT) -> bool:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((ip, port))
        return True
    except (OSError, socket.timeout):
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass


def _subnet_scan_for_rtsp() -> List[str]:
    hosts = _local_subnet_hosts()
    if not hosts:
        return []
    found: List[str] = []
    with ThreadPoolExecutor(max_workers=SCAN_WORKERS) as pool:
        futures = {pool.submit(_tcp_probe, h): h for h in hosts}
        for fut in as_completed(futures):
            if fut.result():
                found.append(futures[fut])
    return found


# =============================================================================
# Top-level discovery flow
# =============================================================================

def _env_override() -> Optional[CameraCandidate]:
    """Honour ``CAMERA_IP`` / ``CAMERA_RTSP_URL`` if explicitly set — useful for
    pinning to a specific camera during debugging."""
    full = os.getenv("CAMERA_RTSP_URL")
    if full:
        info = _validate_rtsp(full)
        if info:
            try:
                ip = urlparse(full).hostname or "unknown"
            except Exception:
                ip = "unknown"
            return CameraCandidate(
                ip=ip, source="env_override", rtsp_url=full, validated=True,
                width=info["width"], height=info["height"],
            )
    ip = os.getenv("CAMERA_IP")
    if ip:
        url = build_rtsp_url(ip)
        if url:
            info = _validate_rtsp(url)
            if info:
                return CameraCandidate(
                    ip=ip, source="env_override", rtsp_url=url, validated=True,
                    width=info["width"], height=info["height"],
                )
    return None


def discover(use_cache: bool = True) -> Dict:
    """Run the full discovery cascade and return a structured result.

    Returns a dict with:
      ``selected``: the validated candidate we'd connect to (or ``None``)
      ``candidates``: every IP we considered, validated or not
      ``timings``: how long each phase took, for diagnostics
    """
    timings: Dict[str, float] = {}
    candidates: List[CameraCandidate] = []

    # 0. Explicit override
    t0 = time.time()
    override = _env_override()
    timings["env_override"] = time.time() - t0
    if override is not None:
        candidates.append(override)
        return _result(override, candidates, timings)

    # 1. Cache
    if use_cache:
        t0 = time.time()
        cached = _try_cache()
        timings["cache"] = time.time() - t0
        if cached is not None:
            candidates.append(cached)
            remember_ip(cached.ip, cached.source)
            return _result(cached, candidates, timings)

    # 2. ONVIF
    t0 = time.time()
    onvif_candidates = _onvif_scan()
    timings["onvif"] = time.time() - t0
    candidates.extend(onvif_candidates)

    selected = _validate_first(onvif_candidates)
    if selected is not None:
        remember_ip(selected.ip, selected.source)
        return _result(selected, candidates, timings)

    # 3. Subnet scan
    t0 = time.time()
    rtsp_ips = _subnet_scan_for_rtsp()
    timings["subnet_scan"] = time.time() - t0

    # Drop IPs already covered by ONVIF, validate the rest
    onvif_ips = {c.ip for c in onvif_candidates}
    new_subnet = [
        CameraCandidate(ip=ip, source="subnet_scan") for ip in rtsp_ips if ip not in onvif_ips
    ]
    candidates.extend(new_subnet)

    selected = _validate_first(new_subnet)
    if selected is not None:
        remember_ip(selected.ip, selected.source)
        return _result(selected, candidates, timings)

    return _result(None, candidates, timings)


def _validate_first(candidates: List[CameraCandidate]) -> Optional[CameraCandidate]:
    """Validate candidates one at a time (RTSP open is sequential — opening
    several at once on the same camera trips it). Mutates each in place."""
    for c in candidates:
        url = build_rtsp_url(c.ip)
        if not url:
            continue
        info = _validate_rtsp(url)
        if info:
            c.rtsp_url = url
            c.validated = True
            c.width = info["width"]
            c.height = info["height"]
            return c
    return None


def select_ip(ip: str) -> Dict:
    """Manually pin the camera to a specific IP (e.g. when discovery returns
    multiple cameras and the admin picks one). Validates first.
    """
    url = build_rtsp_url(ip)
    if not url:
        return {"selected": None, "error": "no_credentials"}
    info = _validate_rtsp(url)
    if not info:
        return {"selected": None, "error": "validation_failed"}
    candidate = CameraCandidate(
        ip=ip, source="manual", rtsp_url=url, validated=True,
        width=info["width"], height=info["height"],
    )
    remember_ip(ip, "manual")
    return _result(candidate, [candidate], {})


def _result(
    selected: Optional[CameraCandidate],
    candidates: List[CameraCandidate],
    timings: Dict[str, float],
) -> Dict:
    return {
        "selected": asdict(selected) if selected else None,
        "candidates": [asdict(c) for c in candidates],
        "timings": {k: round(v, 3) for k, v in timings.items()},
        "state": get_state(),
    }
