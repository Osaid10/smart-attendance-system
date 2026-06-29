"""Regenerate augmented encodings for every demo student.

Reads photos directly from ``Demo Data/{regNum}-{Name}/*`` (bypassing the
backend DB, which stores relative paths that don't resolve from
``ai-service/``) and calls ``generate_encodings_for_images(augment=True)``
so each photo yields 1 + 8 variants. Tighter, more pose-robust clusters
than the 5-point clusters produced by the HTTP upload path.

Run from the repo root:
    cd ai-service && python ../scripts/rebuild_demo_encodings.py
"""
from __future__ import annotations

import os
import re
import sqlite3
import sys
from pathlib import Path

# Make ai-service imports work regardless of cwd.
AI_DIR = Path(__file__).resolve().parent.parent / "ai-service"
sys.path.insert(0, str(AI_DIR))

from app.services.model_loader import model_loader  # noqa: E402
from app.services.recognition_service import generate_encodings_for_images  # noqa: E402
from app.services.encoding_store import encoding_store  # noqa: E402
from app.services.projection_head import projection_head  # noqa: E402
from app.services.classifier import face_classifier  # noqa: E402
import numpy as np  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
DEMO_DIR = REPO_ROOT / "Demo Data"
DB_PATH = REPO_ROOT / "backend" / "prisma" / "dev.db"

FOLDER_RE = re.compile(r"^(\d{7})\s*-\s*(.+?)\s*$")


def scan_demo_folders() -> list[tuple[str, str, list[Path]]]:
    """Return list of (regNum, folderName, photoPaths)."""
    out = []
    for child in sorted(DEMO_DIR.iterdir()):
        if not child.is_dir():
            continue
        m = FOLDER_RE.match(child.name)
        if not m:
            continue
        photos = sorted(child.glob("*.jpeg")) + sorted(child.glob("*.jpg")) + sorted(child.glob("*.png")) + sorted(child.glob("*.JPG"))
        photos = list(dict.fromkeys(photos))  # dedupe (case-insensitive fs)
        if photos:
            out.append((m.group(1), child.name, photos))
    return out


def get_student_id_for_reg(conn: sqlite3.Connection, reg_num: str) -> tuple[str, str, str] | None:
    row = conn.execute(
        "SELECT id, first_name, last_name FROM students WHERE registration_number=? AND deleted_at IS NULL",
        (reg_num,),
    ).fetchone()
    if not row:
        return None
    return (row[0], row[1], row[2])


def main() -> int:
    if not DEMO_DIR.exists():
        print(f"ERROR: {DEMO_DIR} not found", file=sys.stderr)
        return 1
    if not DB_PATH.exists():
        print(f"ERROR: {DB_PATH} not found", file=sys.stderr)
        return 1

    print("Loading models...")
    model_loader.load_models()
    projection_head.load()
    if not projection_head.is_loaded:
        print("ERROR: projection head not loaded — cannot write 128-d encodings", file=sys.stderr)
        return 1

    conn = sqlite3.connect(str(DB_PATH))
    folders = scan_demo_folders()
    print(f"Found {len(folders)} demo-student folders")

    for reg, folder_name, photos in folders:
        s = get_student_id_for_reg(conn, reg)
        if not s:
            print(f"[{reg}] not in DB, skipping")
            continue
        student_id, first, last = s
        name = f"{first} {last}".strip()
        print(f"\n[{reg}] {name} — {len(photos)} photos, generating with augmentation...")

        # Wipe any stale encodings for this student.
        encoding_store.delete_encodings(student_id)

        # Augmentation is OFF — empirically, 45 scattered augmented encodings
        # per student in a 119-class pool hurt cross-class separation more
        # than they helped intra-class tightness. 5 clean encodings per
        # photo matches the original (working) enrolment state.
        encodings = generate_encodings_for_images(
            [str(p) for p in photos], augment=False,
        )
        if not encodings:
            print(f"  FAILED: no encodings generated")
            continue
        print(f"  generated {len(encodings)} raw encodings")

        encoding_store.save_encodings(student_id, encodings, {
            "registrationNumber": reg,
            "name": name,
        })

        # Outlier removal (1.5σ) matches the mainline enrollment script's behaviour.
        kept, removed = encoding_store.remove_outlier_encodings(student_id, max_std_devs=1.5)
        if removed:
            print(f"  outlier pass: kept {kept}, removed {removed}")

        stats = encoding_store.compute_student_stats(student_id)
        if stats:
            print(f"  stats: intra_mean={stats['mean_intra_dist']:.3f}  "
                  f"intra_max={stats['max_intra_dist']:.3f}  n={stats['num_encodings']}")

        # Project to 128-d + save centroid. Same routine as the HTTP endpoint's
        # post-save hook, so the matching pipeline sees a consistent shape.
        enc_dir = os.path.join(AI_DIR, "encodings", student_id)
        raw = np.load(os.path.join(enc_dir, "encodings.npy"))
        proj = projection_head.project(raw)
        np.save(os.path.join(enc_dir, "projected_encodings.npy"), proj)
        centroid = proj.mean(axis=0)
        norm = np.linalg.norm(centroid)
        if norm > 0:
            centroid = centroid / norm
        np.save(os.path.join(enc_dir, "projected_centroid.npy"), centroid)
        encoding_store.invalidate_cache(student_id)
        print(f"  projected {proj.shape} -> written")

    conn.close()

    # SVM retrain across ALL students (projected space), same as reproject_encodings.py.
    print("\nRetraining SVM across all students on projected encodings...")
    all_ids = encoding_store.get_all_student_ids()
    projected: dict[str, np.ndarray] = {}
    for sid in all_ids:
        data = encoding_store.get_encodings(sid)
        if data and data.get("projected_np") is not None:
            projected[sid] = data["projected_np"]
    if len(projected) >= 2:
        result = face_classifier.train(projected)
        print(f"  SVM: {result.get('classes')} classes, {result.get('samples')} samples, "
              f"ok={result.get('success')}")

    print("\nDone.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
