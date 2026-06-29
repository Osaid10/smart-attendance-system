"""Seed 10 courses with daily schedules, assign to teacher, enroll all students.

Creates:
  - 10 courses (CS/EE mix)
  - 10 course offerings in the existing Spring 2026 session
  - 10 schedules (one per course per day, spread 08:00-17:00)
  - Teacher assigned to all 10
  - All students enrolled in all 10

Run:
    python scripts/seed_classes.py
"""
from __future__ import annotations

import sqlite3
import uuid
import os
from pathlib import Path
from datetime import datetime

REPO = Path(__file__).resolve().parent.parent
DB = REPO / "backend" / "prisma" / "dev.db"

COURSES = [
    ("CS101", "Introduction to Computing"),
    ("CS201", "Data Structures"),
    ("CS301", "Artificial Intelligence"),
    ("CS302", "Database Systems"),
    ("CS401", "Senior Project"),
    ("EE101", "Circuit Analysis"),
    ("EE201", "Signals & Systems"),
    ("EE301", "Digital Logic Design"),
    ("EE302", "Electromagnetic Theory"),
    ("EE401", "Control Systems"),
]

# 10 time slots spread across the day
SLOTS = [
    ("08:00", "09:00"),
    ("09:00", "10:00"),
    ("10:00", "11:00"),
    ("11:00", "12:00"),
    ("12:00", "13:00"),
    ("13:00", "14:00"),
    ("14:00", "15:00"),
    ("15:00", "16:00"),
    ("16:00", "17:00"),
    ("17:00", "18:00"),
]

DAYS = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY"]


def main():
    conn = sqlite3.connect(str(DB))
    conn.row_factory = sqlite3.Row
    now = datetime.utcnow().isoformat() + "Z"

    # Get existing session + teacher
    session = conn.execute(
        "SELECT id FROM academic_sessions WHERE is_current=1 LIMIT 1"
    ).fetchone()
    if not session:
        print("ERROR: no current academic session")
        return
    session_id = session["id"]

    teacher = conn.execute("SELECT id FROM teachers LIMIT 1").fetchone()
    if not teacher:
        print("ERROR: no teacher found")
        return
    teacher_id = teacher["id"]

    # Get classrooms (use first 10, or first available)
    classrooms = conn.execute(
        "SELECT id FROM classrooms WHERE is_active=1 AND deleted_at IS NULL LIMIT 10"
    ).fetchall()
    classroom_ids = [c["id"] for c in classrooms]

    # Get all active students
    students = conn.execute(
        "SELECT id FROM students WHERE is_active=1 AND deleted_at IS NULL"
    ).fetchall()
    student_ids = [s["id"] for s in students]
    print(f"Session: {session_id[:12]}")
    print(f"Teacher: {teacher_id[:12]}")
    print(f"Classrooms: {len(classroom_ids)}")
    print(f"Students: {len(student_ids)}")

    created_courses = 0
    created_offerings = 0
    created_schedules = 0
    created_enrollments = 0
    created_assignments = 0

    for i, (code, name) in enumerate(COURSES):
        # Upsert course
        existing = conn.execute(
            "SELECT id FROM courses WHERE code=? AND deleted_at IS NULL", (code,)
        ).fetchone()
        if existing:
            course_id = existing["id"]
            print(f"  [{i+1}] Course {code} exists")
        else:
            course_id = str(uuid.uuid4())
            conn.execute(
                "INSERT INTO courses (id, code, name, credit_hours, is_active, created_at, updated_at) "
                "VALUES (?, ?, ?, 3, 1, ?, ?)",
                (course_id, code, name, now, now),
            )
            created_courses += 1
            print(f"  [{i+1}] Created course {code}")

        # Upsert course offering
        existing_off = conn.execute(
            "SELECT id FROM course_offerings WHERE course_id=? AND session_id=? AND section='A' AND deleted_at IS NULL",
            (course_id, session_id),
        ).fetchone()
        if existing_off:
            offering_id = existing_off["id"]
        else:
            offering_id = str(uuid.uuid4())
            conn.execute(
                "INSERT INTO course_offerings (id, course_id, session_id, section, max_capacity, is_active, created_at, updated_at) "
                "VALUES (?, ?, ?, 'A', 120, 1, ?, ?)",
                (offering_id, course_id, session_id, now, now),
            )
            created_offerings += 1

        # Teacher assignment (upsert)
        existing_assign = conn.execute(
            "SELECT id FROM teacher_course_assignments WHERE teacher_id=? AND course_offering_id=?",
            (teacher_id, offering_id),
        ).fetchone()
        if not existing_assign:
            conn.execute(
                "INSERT INTO teacher_course_assignments (id, teacher_id, course_offering_id, is_primary, assigned_at, created_at, updated_at) "
                "VALUES (?, ?, ?, 1, ?, ?, ?)",
                (str(uuid.uuid4()), teacher_id, offering_id, now, now, now),
            )
            created_assignments += 1

        # Schedules: one slot per day for this course
        slot_start, slot_end = SLOTS[i % len(SLOTS)]
        for day in DAYS:
            existing_sched = conn.execute(
                "SELECT id FROM schedules WHERE course_offering_id=? AND day_of_week=? AND deleted_at IS NULL",
                (offering_id, day),
            ).fetchone()
            if not existing_sched:
                classroom_id = classroom_ids[i % len(classroom_ids)] if classroom_ids else None
                conn.execute(
                    "INSERT INTO schedules (id, course_offering_id, classroom_id, day_of_week, start_time, end_time, is_active, created_at, updated_at) "
                    "VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?)",
                    (str(uuid.uuid4()), offering_id, classroom_id, day, slot_start, slot_end, now, now),
                )
                created_schedules += 1

        # Enroll ALL students in this offering
        for sid in student_ids:
            existing_enroll = conn.execute(
                "SELECT id FROM student_enrollments WHERE student_id=? AND course_offering_id=?",
                (sid, offering_id),
            ).fetchone()
            if not existing_enroll:
                conn.execute(
                    "INSERT INTO student_enrollments (id, student_id, course_offering_id, status, enrolled_at, created_at, updated_at) "
                    "VALUES (?, ?, ?, 'enrolled', ?, ?, ?)",
                    (str(uuid.uuid4()), sid, offering_id, now, now, now),
                )
                created_enrollments += 1

    conn.commit()
    conn.close()

    print(f"\nDone:")
    print(f"  Courses created:     {created_courses}")
    print(f"  Offerings created:   {created_offerings}")
    print(f"  Assignments created: {created_assignments}")
    print(f"  Schedules created:   {created_schedules}")
    print(f"  Enrollments created: {created_enrollments}")


if __name__ == "__main__":
    main()
