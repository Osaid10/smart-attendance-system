"""Point the two demo students at their GIKI mailboxes.

The original enrollment script wrote `{regNum}@student.university.edu` as a
placeholder email. For the email-notification demo we want the real addresses.

Run once:
    python scripts/update_student_emails.py
"""
from __future__ import annotations

import os
import sys
import requests

BACKEND = os.getenv("BACKEND_URL", "http://localhost:3000/api/v1")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@university.edu")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

UPDATES = [
    {"registrationNumber": "2022488", "email": "u2022488@giki.edu.pk"},
    {"registrationNumber": "2022568", "email": "u2022568@giki.edu.pk"},
]


def login() -> str:
    r = requests.post(
        f"{BACKEND}/auth/login",
        json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD},
        timeout=10,
    )
    r.raise_for_status()
    return r.json()["data"]["tokens"]["accessToken"]


def find_student(token: str, reg_num: str) -> dict | None:
    r = requests.get(
        f"{BACKEND}/admin/students",
        params={"search": reg_num, "limit": 5},
        headers={"Authorization": f"Bearer {token}"},
        timeout=10,
    )
    r.raise_for_status()
    for s in r.json()["data"]["items"]:
        if s.get("registrationNumber") == reg_num:
            return s
    return None


def update_email(token: str, student_id: str, email: str) -> dict:
    # The PUT route runs `updateStudentValidation`, which accepts `email`
    # when present. Firstname / lastname / registration aren't re-sent so they
    # stay untouched.
    r = requests.put(
        f"{BACKEND}/admin/students/{student_id}",
        json={"email": email},
        headers={"Authorization": f"Bearer {token}"},
        timeout=15,
    )
    if not r.ok:
        print(f"  ERROR {r.status_code}: {r.text[:300]}")
        r.raise_for_status()
    return r.json().get("data", {})


def main() -> int:
    token = login()
    print(f"[auth] logged in as {ADMIN_EMAIL}")

    for u in UPDATES:
        student = find_student(token, u["registrationNumber"])
        if not student:
            print(f"[{u['registrationNumber']}] NOT FOUND — skipping")
            continue
        if student.get("email") == u["email"]:
            print(f"[{u['registrationNumber']}] already {u['email']} — no change")
            continue
        print(f"[{u['registrationNumber']}] {student.get('email')} -> {u['email']}")
        update_email(token, student["id"], u["email"])

    print("\nDone.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
