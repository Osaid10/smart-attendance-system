# Attendance Management System

> AI-powered, camera-based attendance tracking for educational institutions.

A fully functional, production-ready web platform that replaces manual roll-call with real-time facial recognition. A teacher opens a session, the IP camera scans the room, and every enrolled student is marked present — automatically.

---

## Features

### For Teachers
- **Live camera attendance** — point an IP camera at the classroom, click Start, and walk away
- **Single-image upload** — upload a class photo when no live camera is available
- **Manual override** — one-click buttons to mark any student Present / Late / Absent / Excused
- **Session finalization** — lock attendance when done; no further edits allowed
- **Excel export** — download the attendance sheet for any session with one click
- **History view** — browse all past sessions with status and record counts

### For Administrators
- Full CRUD for Students, Teachers, Courses, Classrooms, and Timetables
- Manage academic sessions (semesters), course offerings, and student enrollments
- Assign teachers to courses; track primary vs. secondary instructors
- Camera management — discover and configure the IP camera from the UI
- Audit log — every create / update / delete / login action is recorded with the actor, timestamp, and before/after values
- Email notifications — students receive a confirmation email when their face is recognized (Gmail SMTP, configurable)

### For Developers / QA
- Dedicated **Tester** role with a full-featured debug dashboard
- Bulk-upload test photos and inspect per-student confidence scores, face distances, and match quality
- Live camera controls: flash toggle, live-detection overlay, auto-capture mode
- View all enrolled students and their face-encoding counts

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | React 19, TypeScript, Vite, Tailwind CSS 4 |
| **Backend** | Node.js 18+, Express, TypeScript, Prisma ORM |
| **Database** | SQLite (file-based, zero-config; swap to PostgreSQL in one line) |
| **AI Service** | Python 3.10+, FastAPI, FaceNet, MTCNN, RetinaFace, scikit-learn SVM |
| **Camera** | IMOU / Dahua RTSP cameras; ONVIF auto-discovery |
| **Auth** | JWT access + refresh tokens, bcryptjs, role-based access control |
| **Deployment** | Oracle Cloud Always-Free VM, Nginx reverse proxy, systemd services |

---

## System Architecture

```
Browser (React SPA)
        │
        ▼ HTTPS
   Nginx (reverse proxy)
    │              │
    ▼              ▼
Backend :3000   Static files
(Node/Express)
    │
    ├── Auth / RBAC
    ├── Admin APIs (students, courses, classrooms, timetables)
    ├── Teacher APIs (attendance sessions, schedule)
    ├── Audit log middleware
    └── AI Service Client
              │
              ▼ HTTP
        AI Service :8001
        (Python / FastAPI)
              │
              ├── MTCNN + RetinaFace (face detection)
              ├── FaceNet 512-d → 128-d projection (recognition)
              ├── SVM ensemble confirmation
              ├── Hungarian deduplication
              └── RTSP camera client (ONVIF discovery + MJPEG stream)
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for a detailed breakdown of the AI recognition pipeline and data model.

---

## Project Structure

```
.
├── backend/            # Node.js / Express API
│   ├── prisma/         # Database schema and migrations
│   └── src/
│       ├── modules/    # Feature modules (auth, students, attendance, …)
│       ├── middleware/ # Auth, RBAC, audit logging
│       └── integrations/
├── frontend/           # React + Vite SPA
│   └── src/
│       ├── pages/      # Teacher, Admin, Tester pages
│       └── components/
├── ai-service/         # Python FastAPI service
│   └── app/
│       ├── models/     # Face detector wrappers
│       └── services/   # Recognition, camera, encoding, SVM
├── scripts/            # Utility / migration scripts
├── ARCHITECTURE.md     # System design deep-dive
└── DEPLOYMENT.md       # Step-by-step production setup (Oracle Cloud)
```

---

## Quick Start (Development)

### Prerequisites
- Node.js 18+
- Python 3.10+
- An IMOU/Dahua-compatible IP camera (or use the single-image upload fallback)

### 1. Backend

```bash
cd backend
cp .env.example .env          # fill in JWT secrets
npm install
npx prisma migrate dev
npx prisma db seed
npm run dev
# API available at http://localhost:3000
```

### 2. AI Service

```bash
cd ai-service
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env          # fill in camera credentials
DEV_MODE=true python run.py
# AI service available at http://localhost:8001
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
# App available at http://localhost:5173
```

### Default Credentials (seed data)

| Role | Email | Password |
|---|---|---|
| Admin | admin@university.edu | admin123 |
| Teacher | teacher@university.edu | teacher123 |
| Tester | tester@university.edu | tester123 |

> Change all passwords immediately in any non-development environment.

---

## Face Recognition Pipeline

The AI service runs a three-pass pipeline on each class photo or camera frame:

1. **Detection** — MTCNN primary detector + RetinaFace fallback; multi-scale for large images; quality filtering (sharpness, size, pose, brightness)
2. **Embedding** — FaceNet generates 512-d vectors, projected to 128-d via a domain-adapted projection head trained on classroom data
3. **Matching & Deduplication** — L2 nearest-neighbour with per-student adaptive thresholds; SVM ensemble confidence boost; Hungarian algorithm for optimal one-to-one face↔student assignment

For live sessions, a background worker captures frames at a configurable rate (default 1 Hz), accumulates recognition votes across frames, and marks a student present once they reach the configured threshold (default 60% of snapshots).

---

## Recognition Accuracy

**~94% recognition accuracy**, measured during live classroom testing across
**3 class batches totalling roughly 150 students**, running against the live
IP-camera (RTSP) feed through the full three-pass pipeline above.

### How that was measured, and what it is not

The figure comes from **human-verified live sessions** — attendance marked by the
system was checked against who was actually in the room. It is a real operating
measurement, not a laboratory benchmark, and it is quoted as approximate because
it was recorded per session rather than from a single scripted run.

The repository also ships an evaluation harness at
`ai-service/tests/eval_recognition.py`, which reports precision / recall /
accuracy / F1 per photo. **Read its numbers as regression detection, not as an
independent accuracy benchmark.** The committed `ground_truth.json` was produced
by that script's own `--seed` mode, which seeds labels from the system's current
high-confidence matches — every entry carries `"source": "seeded_autolabel"`. It
covers 10 photos and 107 face instances. Grading the pipeline against labels the
pipeline itself produced is circular, so it is good for catching a regression
between two versions and cannot establish how accurate the system actually is.

Making that harness authoritative needs human-verified boxes rather than seeded
ones. Until then, the ~94% above is the honest headline and the harness is the
regression net underneath it.

---

## Production Deployment

Full step-by-step guide in [DEPLOYMENT.md](DEPLOYMENT.md), covering:
- Oracle Cloud Always-Free VM setup (4 vCPUs, 24 GB RAM — zero cost)
- Nginx reverse proxy configuration
- Systemd service files for auto-restart
- Let's Encrypt SSL via DuckDNS
- Environment variable reference

---

## Running Tests

```bash
chmod +x run_tests.sh
./run_tests.sh
```

The test suite covers authentication, RBAC enforcement, all admin and teacher API endpoints, the AI service health check, face recognition, and Excel export.

---

## Included Demo Data

The repository ships with:
- **112 pre-enrolled students** (Batch 2022 and 2023) with face encodings already generated
- Pre-trained FaceNet projection head and SVM classifier
- Seeded courses, classrooms, timetable entries, and a sample academic session

This allows an immediate end-to-end demo without any manual data-entry.
