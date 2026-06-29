"""Enroll every student in the ``Demo Data/`` folder.

Scans subdirectories of ``Demo Data/`` whose names look like
``{regNum}-{Name}`` or ``{regNum}- {Name}``, creates each student via the
backend admin API, uploads their photos, and lets the backend auto-trigger
face-encoding generation on the AI service. Idempotent — students already in
the DB (matched by registration number) are skipped, not re-created.

Run:
    python scripts/enroll_demo_students.py
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

import requests

BACKEND = os.getenv("BACKEND_URL", "http://localhost:3000/api/v1")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@university.edu")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

REPO_ROOT = Path(__file__).resolve().parent.parent
DEMO_DIR = REPO_ROOT / "Demo Data"

# Directory name pattern: seven-digit reg number, a dash (optionally with
# surrounding whitespace), and the rest is the student's name.
FOLDER_RE = re.compile(r"^(\d{7})\s*-\s*(.+?)\s*$")

# Overrides for folders whose name doesn't carry the student's full legal name.
# Keyed by registration number.
NAME_OVERRIDES: dict[str, tuple[str, str]] = {
    "2023626": ("Sabihuddin", "Siddiqui"),
}


def scan_students() -> list[dict]:
    """Enumerate Demo Data/ and return one dict per subfolder we can parse."""
    out: list[dict] = []
    if not DEMO_DIR.exists():
        return out
    for child in sorted(DEMO_DIR.iterdir()):
        if not child.is_dir():
            continue
        m = FOLDER_RE.match(child.name)
        if not m:
            print(f"SKIP: {child.name!r} doesn't match the {{regNum}}-{{Name}} pattern")
            continue
        reg_num = m.group(1)
        if reg_num in NAME_OVERRIDES:
            first, last = NAME_OVERRIDES[reg_num]
        else:
            # Split "First Middle Last" into first + rest-as-last. First token
            # is first name, everything after is last name (keeps multi-word
            # surnames). If the folder name carries only one word, use "-" as
            # a placeholder since the admin validator requires a non-empty
            # last name.
            full_name = m.group(2).strip()
            parts = full_name.split(None, 1)
            first = parts[0]
            last = parts[1] if len(parts) > 1 else "-"
        out.append({
            "folder": child.name,
            "registrationNumber": reg_num,
            "firstName": first,
            "lastName": last,
        })
    return out


def login() -> str:
    r = requests.post(
        f"{BACKEND}/auth/login",
        json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD},
        timeout=10,
    )
    r.raise_for_status()
    token = r.json()["data"]["tokens"]["accessToken"]
    print(f"[auth] logged in as {ADMIN_EMAIL}")
    return token


def find_existing_student(token: str, reg_num: str) -> str | None:
    r = requests.get(
        f"{BACKEND}/admin/students",
        params={"search": reg_num, "limit": 5},
        headers={"Authorization": f"Bearer {token}"},
        timeout=10,
    )
    r.raise_for_status()
    for s in r.json()["data"]["items"]:
        if s.get("registrationNumber") == reg_num:
            return s["id"]
    return None


def create_student(token: str, student: dict) -> str:
    existing = find_existing_student(token, student["registrationNumber"])
    if existing:
        print(f"[{student['registrationNumber']}] already exists ({existing}) — reusing")
        return existing
    r = requests.post(
        f"{BACKEND}/admin/students",
        json={
            "registrationNumber": student["registrationNumber"],
            "firstName": student["firstName"],
            "lastName": student["lastName"],
            # Demo convention for GIKI students — matches the email update
            # script and the PRD's institutional address format.
            "email": f"u{student['registrationNumber']}@giki.edu.pk",
        },
        headers={"Authorization": f"Bearer {token}"},
        timeout=15,
    )
    if not r.ok:
        print(f"[{student['registrationNumber']}] create failed: {r.status_code} {r.text[:300]}")
        r.raise_for_status()
    sid = r.json()["data"]["id"]
    print(f"[{student['registrationNumber']}] created student id={sid}")
    return sid


def upload_photos(token: str, student_id: str, photo_paths: list[Path]) -> dict:
    files = []
    for p in photo_paths:
        files.append(("images", (p.name, open(p, "rb"), "image/jpeg")))
    try:
        r = requests.post(
            f"{BACKEND}/admin/students/{student_id}/face-images",
            files=files,
            headers={"Authorization": f"Bearer {token}"},
            timeout=180,  # auto-encoding can take a while for 5 images + augmentation
        )
    finally:
        for _, (_, fh, _) in files:
            try:
                fh.close()
            except Exception:
                pass
    if not r.ok:
        print(f"  upload failed: {r.status_code} {r.text[:300]}")
        r.raise_for_status()
    return r.json().get("data", {})


def main() -> int:
    if not DEMO_DIR.exists():
        print(f"ERROR: {DEMO_DIR} not found", file=sys.stderr)
        return 1

    students = scan_students()
    if not students:
        print(f"ERROR: no {{regNum}}-{{Name}} folders under {DEMO_DIR}", file=sys.stderr)
        return 1
    print(f"[scan] found {len(students)} demo student folder(s) in {DEMO_DIR}")

    token = login()
    uploaded_ids: list[str] = []

    for s in students:
        folder = DEMO_DIR / s["folder"]
        photos = sorted(folder.glob("*.jpeg")) + sorted(folder.glob("*.jpg")) + sorted(folder.glob("*.png"))
        if not photos:
            print(f"SKIP: no photos in {folder}")
            continue
        print(f"\n[{s['registrationNumber']}] {s['firstName']} {s['lastName']} — {len(photos)} photos")
        sid = create_student(token, s)
        result = upload_photos(token, sid, photos)
        uploaded_ids.append(sid)
        # result is an array of image records — just note the count, not the
        # full rows, so the console stays readable.
        if isinstance(result, list):
            print(f"  uploaded {len(result)} photos, encoding gen triggered")
        else:
            print(f"  upload result: {result}")

    print(f"\nDone. Processed {len(uploaded_ids)} student(s). "
          f"Verify on http://localhost:3001/admin/students")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
