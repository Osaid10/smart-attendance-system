# Architecture

This document describes the internal design of the Attendance Management System.

---

## Overview

The system is split into three independent services that communicate over HTTP:

| Service | Language / Framework | Port | Responsibility |
|---|---|---|---|
| **Backend** | Node.js 18 / Express / TypeScript | 3000 | REST API, business logic, auth, database |
| **Frontend** | React 19 / Vite / TypeScript | 5173 (dev) | SPA served as static files in production |
| **AI Service** | Python 3.10 / FastAPI | 8001 | Face detection, recognition, camera integration |

In production, Nginx sits in front of all three: it terminates HTTPS, serves the built React bundle, and reverse-proxies `/api` requests to the backend. The backend calls the AI service directly over the internal network.

---

## Backend

### Module Structure

```
backend/src/
├── app.ts                  # Express app bootstrap, middleware chain, route mounting
├── config/
│   ├── index.ts            # Validated environment config (throws on missing vars)
│   ├── database.ts         # Prisma client singleton
│   └── logger.ts           # Winston logger (file + console)
├── middleware/
│   ├── auth.middleware.ts  # JWT verification; populates req.user
│   ├── rbac.middleware.ts  # Role guards: adminOnly, teacherOnly, testerOnly
│   └── audit.middleware.ts # Wraps mutating routes; records before/after to AuditLog
├── integrations/
│   └── ai-service/
│       └── ai-service.client.ts  # Typed HTTP client for the AI service REST API
├── shared/
│   └── response.ts         # Standardised JSON response helpers
└── modules/
    ├── auth/               # Login, logout, token refresh, password change
    ├── students/           # Student CRUD + face image upload
    ├── teachers/           # Teacher CRUD + credential reset
    ├── courses/            # Courses, offerings, enrollments, teacher assignments
    ├── classrooms/         # Classroom inventory
    ├── timetables/         # Schedule entries
    ├── attendance/         # Sessions, snapshots, records, live camera control
    ├── camera/             # Camera discovery and selection
    ├── audit/              # Audit log queries
    └── testing/            # Tester-role debug endpoints
```

Each module follows the same three-file pattern: `*.routes.ts` (Express router) → `*.controller.ts` (request parsing, response shaping) → `*.service.ts` (business logic, Prisma calls).

### Database (Prisma / SQLite)

Key entities and their relationships:

```
AcademicSession
  └── CourseOffering (Course × AcademicSession × Section)
        ├── StudentEnrollment  →  Student
        ├── TeacherCourseAssignment  →  Teacher
        ├── Schedule (DayOfWeek × TimeSlot × Classroom)
        └── AttendanceSession
              ├── AttendanceRecord  →  Student
              ├── AttendanceSnapshot  (per-frame camera data)
              └── AttendanceImage    (stored class photos)

Student
  ├── StudentFaceImages    (raw photos used for training)
  └── StudentFaceEncodings (128-d FaceNet vectors)

User (Admin / Teacher)
  ├── Teacher  (extends User with department, designation)
  └── RefreshToken

AuditLog  (append-only; one row per mutating action)
SystemSettings  (key-value store for runtime config)
```

**Why SQLite?** The system is designed to run on a single Oracle Cloud VM. SQLite is zero-config, requires no separate server process, and is fast enough for the expected load (one school, hundreds of students). Migrating to PostgreSQL requires one line in `prisma/schema.prisma` (`provider = "postgresql"`) plus a `DATABASE_URL` pointing to a Postgres instance — all queries are Prisma-abstracted and database-agnostic.

### Authentication

- **Access tokens** — short-lived JWT (default 15 min), signed with `JWT_ACCESS_SECRET`
- **Refresh tokens** — long-lived JWT (default 7 days), stored hashed in `RefreshToken` table; revocable on logout
- **RBAC** — three roles enforced at the route middleware level: `ADMIN`, `TEACHER`, `TESTER`

### Audit Logging

The `audit.middleware.ts` wraps every non-GET route:
1. Reads the current DB record before the handler runs (the "before" snapshot)
2. Lets the handler execute
3. Reads the updated record (the "after" snapshot)
4. Writes one `AuditLog` row with user ID, action, entity type/ID, old JSON, new JSON, IP, and user agent

This provides a full change history for compliance without any manual instrumentation in service code.

---

## AI Service

### Service Layout

```
ai-service/
├── run.py                  # Uvicorn entry point (DEV_MODE env toggles reload)
└── app/
    ├── main.py             # FastAPI app, CORS, lifespan (model loading)
    ├── api/routes/
    │   ├── recognition.py  # POST /recognize — process uploaded image
    │   ├── encodings.py    # POST /encodings/generate — enroll student
    │   ├── camera.py       # GET /camera/stream, /snapshot, POST /recognize, live-detection
    │   ├── feedback.py     # (reserved for future model refinement)
    │   └── health.py       # GET /health
    ├── models/
    │   └── face_detector.py  # MTCNN + RetinaFace wrapper with quality filters
    └── services/
        ├── model_loader.py     # Singleton; loads FaceNet + projection head on startup
        ├── recognition_service.py  # Full three-pass pipeline (see below)
        ├── encoding_store.py   # In-memory embedding cache, loaded from backend DB
        ├── classifier.py       # SVM training and inference
        ├── projection_head.py  # 512-d → 128-d learned projection
        ├── camera_service.py   # RTSP client, MJPEG streaming, CLAHE flash, live worker
        └── camera_discovery.py # ONVIF WS-Discovery + subnet TCP scan
```

### Face Recognition Pipeline

The pipeline runs in three passes on every image (class photo or camera frame):

**Pass 1 — Detection & Quality Filtering**
1. MTCNN detects all faces; RetinaFace runs as fallback if MTCNN returns nothing
2. Multi-scale detection for images wider than 800 px (catches small/distant faces)
3. Each crop is quality-checked: minimum size (20 px), aspect ratio, eye-distance ratio (rejects side-profile faces), FFT sharpness score, brightness bounds
4. Faces too small for the model are optionally upscaled via FSRCNN super-resolution (falls back to Lanczos)

**Pass 2 — Embedding**
1. All valid crops are batched into a single FaceNet forward pass (3-5× faster than per-image)
2. Optional test-time augmentation: horizontal flip, average both embeddings (off by default)
3. The 512-d vector is projected to 128-d via the domain-adapted projection head
4. Embeddings are L2-normalised if TTA is active

**Pass 3 — Matching & Deduplication**
1. L2 nearest-neighbour search against every enrolled student's stored embeddings
2. Per-student adaptive thresholds (computed from intra-student embedding spread at enrolment time)
3. Margin-based confidence penalty: if the top-2 matches are close together, confidence is reduced
4. SVM ensemble: if the SVM classifier agrees (probability ≥ 30%), confidence is boosted by 30%
5. **Hungarian algorithm** (`scipy.optimize.linear_sum_assignment`) solves the globally optimal one-to-one face↔student assignment, preventing two faces being matched to the same student

**Live sessions** run a background thread that repeats the full pipeline at a configurable rate (default 1 Hz). Each student accumulates a vote count across frames. The teacher's UI shows a live tally; the backend marks a student present once they exceed the configured threshold (default 60% of snapshots).

### Camera Integration

- **Protocol** — RTSP (H.264 stream), credentials and path set via `.env`
- **Discovery cascade** — cached IP → ONVIF WS-Discovery (multicast UDP) → /24 subnet TCP-554 scan; validated by actually opening the RTSP stream before committing
- **Background reader thread** — continuously pulls frames into a ring buffer, decoupling frame acquisition from recognition latency
- **Virtual flash** — CLAHE (contrast-limited adaptive histogram equalisation) applied to the Y channel when software brightness boost is enabled; thread-safe implementation
- **Rotation** — `CAMERA_ROTATE` env var applies 0°/90°/180°/270° rotation (useful for ceiling-mounted cameras)
- **Auto-reconnect** — exponential backoff; triggers fresh discovery after 5 consecutive open failures

### Enrolment (Encoding Generation)

Run `python generate_encodings.py` to enrol students:
1. Loads face images from the backend `storage/` directory
2. For each student: detects the best-quality face, generates embedding, applies 8 identity-preserving augmentations (flip, ±8° rotation, ±15% brightness/contrast, ±5 hue, ±10 saturation)
3. Removes outlier augmentations (> 1.5 std devs from the centroid)
4. Computes per-student adaptive threshold from intra-student embedding spread
5. Retrains the SVM classifier on all accumulated embeddings

---

## Frontend

### Page Structure

```
frontend/src/
├── App.tsx                 # Route definitions; role-based redirect on login
├── contexts/               # AuthContext (user state, token refresh logic)
├── lib/                    # Axios instance with auto-refresh interceptor
├── components/
│   └── Layout.tsx          # Sidebar navigation, mobile toggle
└── pages/
    ├── auth/               # Login page
    ├── admin/              # Dashboard, Students, Teachers, Courses, Classrooms,
    │                       #   Timetables, Camera, AuditLogs
    ├── teacher/
    │   ├── Dashboard.tsx       # Today's schedule + quick-start buttons
    │   ├── WeeklySchedule.tsx  # Full week view
    │   ├── AttendanceHistory.tsx
    │   └── AttendanceSession.tsx  # Active session UI (live stream, tally, overrides)
    └── testing/
        └── Dashboard.tsx   # Tester debug dashboard
```

### Key Design Decisions

- **Dark glassmorphism UI** — semi-transparent cards with backdrop-blur; Tailwind utility classes only, no component library dependency
- **Role-based routing** — `App.tsx` reads the JWT role claim and redirects to the appropriate dashboard; unauthorized routes return to login
- **Axios interceptor** — automatically refreshes the access token on 401 and retries the original request, so sessions survive without forcing re-login
- **MJPEG stream** — the live camera preview is an `<img>` tag pointed at the AI service's `/camera/stream` endpoint; no WebSocket or WebRTC complexity required

---

## Data Flow: Live Attendance Session

```
Teacher clicks "Start Live Capture"
        │
        ▼
Backend: POST /attendance/:id/live/start
  → calls AI service POST /camera/live-detection/start (interval, enrolledIds, threshold)
        │
        ▼
AI service: background thread starts
  → pulls RTSP frame every 1/FPS seconds
  → runs full recognition pipeline
  → accumulates per-student vote counts in memory
        │
        ▼  (periodic polling by frontend)
GET /attendance/:id/live/status
  → backend calls AI service GET /camera/live-detection/status
  → returns current vote tallies → frontend updates live tally UI
        │
        ▼
Teacher clicks "Stop Capture"
Backend: POST /attendance/:id/live/stop
  → calls AI service POST /camera/live-detection/stop
  → AI service returns final votes
  → backend computes present/absent per student (votes ÷ total_snapshots ≥ threshold)
  → writes AttendanceRecord rows
  → frontend shows results; teacher can override before submitting
```

---

## Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for the full production setup. In summary:

- **Hosting** — Oracle Cloud Always-Free ARM VM (4 vCPUs, 24 GB RAM, 200 GB disk)
- **Process management** — systemd services for backend and AI service; auto-restart on failure
- **Reverse proxy** — Nginx; terminates HTTPS, serves React build, proxies `/api` and `/ai`
- **SSL** — Let's Encrypt via Certbot + DuckDNS (free subdomain)
- **Database** — SQLite file at `backend/prisma/dev.db`; daily cron backup recommended
