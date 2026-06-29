import { useEffect, useState } from 'react';
import { Camera, RefreshCw, Search, AlertCircle, CheckCircle2, Loader2, Plug } from 'lucide-react';
import api, { getErrorMessage } from '../../lib/api';
import { PageHeader } from '../../components/ui/PageHeader';

interface Candidate {
  ip: string;
  source: string;
  rtsp_url: string | null;
  onvif_xaddrs: string[];
  onvif_types: string[];
  validated: boolean;
  width?: number;
  height?: number;
}

interface DiscoverResult {
  selected: Candidate | null;
  candidates: Candidate[];
  timings: Record<string, number>;
  state: { last_ip?: string; last_source?: string; last_success_ts?: number };
}

interface ConnectionStatus {
  connected: boolean;
  rediscovering: boolean;
  rtspUrl: string | null;
  state: { last_ip?: string; last_source?: string; last_success_ts?: number };
}

const sourceLabel = (s: string) => {
  switch (s) {
    case 'cache':         return 'Cached IP';
    case 'onvif':         return 'ONVIF discovery';
    case 'subnet_scan':   return 'Subnet scan';
    case 'env_override':  return 'CAMERA_IP override';
    case 'manual':        return 'Manual selection';
    default:              return s;
  }
};

export default function CameraSettings() {
  const [status, setStatus] = useState<ConnectionStatus | null>(null);
  const [statusLoading, setStatusLoading] = useState(true);
  const [discovering, setDiscovering] = useState(false);
  const [result, setResult] = useState<DiscoverResult | null>(null);
  const [manualIp, setManualIp] = useState('');
  const [selecting, setSelecting] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [info, setInfo] = useState<string | null>(null);

  const fetchStatus = async () => {
    try {
      const { data } = await api.get('/admin/camera/status');
      setStatus(data.data);
    } catch (e) {
      setError(getErrorMessage(e));
    } finally {
      setStatusLoading(false);
    }
  };

  useEffect(() => {
    fetchStatus();
  }, []);

  const runDiscover = async (skipCache: boolean) => {
    setDiscovering(true);
    setError(null);
    setInfo(null);
    setResult(null);
    try {
      const { data } = await api.post('/admin/camera/discover', { skipCache });
      setResult(data.data);
      if (data.data.selected) {
        setInfo(`Camera bound to ${data.data.selected.ip} via ${sourceLabel(data.data.selected.source)}.`);
      } else if (data.data.candidates?.length === 0) {
        setError('No cameras found on the network. Check that the camera is powered on and on the same LAN.');
      } else {
        setError('Cameras detected but none could be validated. Try entering the IP manually.');
      }
      await fetchStatus();
    } catch (e) {
      setError(getErrorMessage(e));
    } finally {
      setDiscovering(false);
    }
  };

  const selectIp = async (ip: string) => {
    setSelecting(ip);
    setError(null);
    setInfo(null);
    try {
      await api.post('/admin/camera/select', { ip });
      setInfo(`Camera pinned to ${ip}.`);
      await fetchStatus();
    } catch (e) {
      setError(getErrorMessage(e));
    } finally {
      setSelecting(null);
    }
  };

  const onManualSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const ip = manualIp.trim();
    if (!ip) return;
    await selectIp(ip);
    setManualIp('');
  };

  return (
    <div>
      <PageHeader
        title="Camera"
        description="Find the IP camera on the current network. Credentials stay constant; only the IP changes when the camera moves."
        action={
          <div className="flex gap-2">
            <button
              onClick={() => runDiscover(false)}
              disabled={discovering}
              className="px-4 py-2 rounded-xl bg-white/[0.06] hover:bg-white/[0.1] border border-white/[0.08] text-sm text-white/80 disabled:opacity-50 flex items-center gap-2"
            >
              <RefreshCw size={16} className={discovering ? 'animate-spin' : ''} />
              {discovering ? 'Scanning…' : 'Try cached IP'}
            </button>
            <button
              onClick={() => runDiscover(true)}
              disabled={discovering}
              className="px-4 py-2 rounded-xl bg-gradient-to-br from-maroon-700 to-maroon-900 border border-maroon-600/40 text-sm text-white disabled:opacity-50 flex items-center gap-2"
            >
              <Search size={16} />
              Re-scan network
            </button>
          </div>
        }
      />

      {/* Current connection */}
      <div className="rounded-2xl border border-white/[0.06] bg-white/[0.03] p-5 mb-6">
        <div className="flex items-center gap-2 mb-3">
          <Camera size={18} className="text-gold-400" />
          <h2 className="text-base font-semibold text-white/90">Current connection</h2>
        </div>
        {statusLoading ? (
          <p className="text-sm text-white/40">Loading…</p>
        ) : !status ? (
          <p className="text-sm text-white/40">Status unavailable.</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Field label="State">
              {status.rediscovering ? (
                <span className="inline-flex items-center gap-1.5 text-amber-400">
                  <Loader2 size={14} className="animate-spin" /> Reconnecting
                </span>
              ) : status.connected ? (
                <span className="inline-flex items-center gap-1.5 text-emerald-400">
                  <CheckCircle2 size={14} /> Connected
                </span>
              ) : (
                <span className="inline-flex items-center gap-1.5 text-white/50">
                  <AlertCircle size={14} /> Not connected
                </span>
              )}
            </Field>
            <Field label="Last-known IP">
              <span className="font-mono text-sm">{status.state?.last_ip ?? '—'}</span>
              {status.state?.last_source && (
                <span className="ml-2 text-xs text-white/40">via {sourceLabel(status.state.last_source)}</span>
              )}
            </Field>
            <Field label="RTSP URL">
              <span className="font-mono text-xs break-all text-white/70">
                {status.rtspUrl ?? '—'}
              </span>
            </Field>
          </div>
        )}
      </div>

      {/* Banners */}
      {error && (
        <div className="mb-4 rounded-xl border border-red-500/30 bg-red-500/5 px-4 py-3 text-sm text-red-300 flex items-start gap-2">
          <AlertCircle size={16} className="shrink-0 mt-0.5" />
          <span>{error}</span>
        </div>
      )}
      {info && (
        <div className="mb-4 rounded-xl border border-emerald-500/30 bg-emerald-500/5 px-4 py-3 text-sm text-emerald-300 flex items-start gap-2">
          <CheckCircle2 size={16} className="shrink-0 mt-0.5" />
          <span>{info}</span>
        </div>
      )}

      {/* Discovery result */}
      {result && (
        <div className="rounded-2xl border border-white/[0.06] bg-white/[0.03] p-5 mb-6">
          <h2 className="text-base font-semibold text-white/90 mb-3">
            Discovered cameras
            <span className="ml-2 text-xs text-white/40">
              {Object.entries(result.timings).map(([k, v]) => `${k}: ${v}s`).join(' · ')}
            </span>
          </h2>
          {result.candidates.length === 0 ? (
            <p className="text-sm text-white/40">No candidates returned.</p>
          ) : (
            <div className="space-y-2">
              {result.candidates.map((c) => {
                const isSelected = result.selected?.ip === c.ip;
                return (
                  <div
                    key={c.ip}
                    className={`flex items-center justify-between rounded-xl border px-4 py-3 ${
                      isSelected
                        ? 'border-emerald-500/30 bg-emerald-500/5'
                        : 'border-white/[0.06] bg-white/[0.02]'
                    }`}
                  >
                    <div className="min-w-0">
                      <div className="flex items-center gap-3">
                        <span className="font-mono text-sm text-white/90">{c.ip}</span>
                        <span className="text-xs text-white/40">{sourceLabel(c.source)}</span>
                        {c.validated && (
                          <span className="text-xs text-emerald-400 inline-flex items-center gap-1">
                            <CheckCircle2 size={12} />
                            {c.width && c.height ? `${c.width}×${c.height}` : 'Validated'}
                          </span>
                        )}
                        {isSelected && (
                          <span className="text-xs text-emerald-400">· in use</span>
                        )}
                      </div>
                      {c.onvif_types?.length > 0 && (
                        <div className="text-xs text-white/35 mt-1 truncate">
                          {c.onvif_types.slice(0, 3).join(' · ')}
                        </div>
                      )}
                    </div>
                    {!isSelected && (
                      <button
                        onClick={() => selectIp(c.ip)}
                        disabled={selecting !== null}
                        className="px-3 py-1.5 rounded-lg bg-white/[0.06] hover:bg-white/[0.1] border border-white/[0.08] text-xs text-white/80 disabled:opacity-50 flex items-center gap-1.5"
                      >
                        {selecting === c.ip ? (
                          <Loader2 size={12} className="animate-spin" />
                        ) : (
                          <Plug size={12} />
                        )}
                        Use this
                      </button>
                    )}
                  </div>
                );
              })}
            </div>
          )}
        </div>
      )}

      {/* Manual override */}
      <div className="rounded-2xl border border-white/[0.06] bg-white/[0.03] p-5">
        <h2 className="text-base font-semibold text-white/90 mb-1">Manual override</h2>
        <p className="text-xs text-white/40 mb-3">
          If discovery can't find the camera, enter its IP directly. The system validates it before pinning.
        </p>
        <form onSubmit={onManualSubmit} className="flex gap-2">
          <input
            type="text"
            placeholder="192.168.1.75"
            value={manualIp}
            onChange={(e) => setManualIp(e.target.value)}
            className="flex-1 rounded-xl bg-white/[0.04] border border-white/[0.08] px-4 py-2 text-sm font-mono text-white placeholder:text-white/30 focus:outline-none focus:border-maroon-600/60"
          />
          <button
            type="submit"
            disabled={!manualIp.trim() || selecting !== null}
            className="px-4 py-2 rounded-xl bg-white/[0.06] hover:bg-white/[0.1] border border-white/[0.08] text-sm text-white/80 disabled:opacity-50 flex items-center gap-2"
          >
            {selecting === manualIp.trim() ? (
              <Loader2 size={14} className="animate-spin" />
            ) : (
              <Plug size={14} />
            )}
            Pin IP
          </button>
        </form>
      </div>
    </div>
  );
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <div className="text-xs uppercase tracking-wider text-white/40 mb-1">{label}</div>
      <div className="text-white/85">{children}</div>
    </div>
  );
}
