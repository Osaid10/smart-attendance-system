"""Generate per-scene narration MP3s using Edge TTS (free, no API key).

Each scene's text is written to MP3 in `public/audio/sceneN.mp3` so the
Remotion components can <Audio src> them. The script also emits a
`narration.json` manifest so the JS side knows the timing per scene.

Voice: en-US-AriaNeural (clear, neutral female narration). Override via
$VOICE env var if needed.
"""
import os
import json
import asyncio
import edge_tts

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "public", "audio")
MANIFEST = os.path.join(HERE, "src", "narration.json")
VOICE = os.getenv("VOICE", "en-US-AriaNeural")

# Each scene: target duration in seconds + narration text.
# Narration is paced at ~134 wpm; pauses come from punctuation.
SCENES = [
    {
        "id": 1,
        "title": "Cover",
        "seconds": 8,
        "text": (
            "Smart Attendance System Using Facial Image Recognition. "
            "A Final Year Project at GIK Institute."
        ),
    },
    {
        "id": 2,
        "title": "The Problem",
        "seconds": 10,
        "text": (
            "Taking attendance the old way wastes ten minutes per lecture, "
            "gets students wrong, and invites proxy responses. "
            "We replaced it with a single classroom photograph."
        ),
    },
    {
        "id": 3,
        "title": "Solution Overview",
        "seconds": 12,
        "text": (
            "The system has three tiers: a React dashboard for teachers, "
            "a Node and TypeScript backend with role-based access control, "
            "and a Python A I service that handles all face recognition."
        ),
    },
    {
        "id": 4,
        "title": "Recognition Pipeline",
        "seconds": 18,
        "text": (
            "For each photo, MTCNN detects every face, a quality filter rejects "
            "blurry or pose-extreme crops, FaceNet computes a 512-dimensional "
            "embedding, and a custom projection head reduces it to 128 dimensions. "
            "Matching uses minimum L2 distance with adaptive per-student "
            "thresholds and a Hungarian algorithm for optimal assignment."
        ),
    },
    {
        "id": 5,
        "title": "Live Camera Workflow",
        "seconds": 22,
        "text": (
            "For live attendance, a teacher clicks Start. "
            "An IMOU I P camera streams over RTSP. "
            "Three seconds before each snapshot, the browser plays a countdown beep. "
            "A virtual flash brightens the frame. "
            "Snapshots fire every 60 seconds. "
            "Students appearing in 60 percent or more of snapshots are marked present."
        ),
    },
    {
        "id": 6,
        "title": "Results",
        "seconds": 22,
        "text": (
            "On 14 unseen classroom photos with 243 faces and 113 enrolled students, "
            "the production system reaches 94.7 percent recognition. "
            "That's up from an 86 percent baseline. "
            "Eleven of fourteen photos hit 100 percent. "
            "Median processing time is 1.76 seconds per photo on a CPU-only laptop. "
            "Zero false positives."
        ),
    },
    {
        "id": 7,
        "title": "Tech Stack and Future Work",
        "seconds": 16,
        "text": (
            "The full stack is React, Node, TypeScript, Prisma, FastAPI, and "
            "TensorFlow. Three deferred items remain: knowledge distillation "
            "to a smaller model, synthetic enrichment via StyleGAN, and "
            "masked-face support. All documented in the codebase."
        ),
    },
    {
        "id": 8,
        "title": "Closing",
        "seconds": 12,
        "text": (
            "Built by Hassaan Ahmed, Osaid Khan Afridi, Saad Khan, and Najaf. "
            "Advised by Doctor Zaiwar Ali and Doctor Arbab Abdur Rahim. "
            "GIK Institute, April 2026."
        ),
    },
]

# fps must match remotion config
FPS = 30


async def tts_one(text: str, out_path: str):
    rate = "+0%"  # natural
    pitch = "+0Hz"
    communicate = edge_tts.Communicate(text, VOICE, rate=rate, pitch=pitch)
    await communicate.save(out_path)


async def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(MANIFEST), exist_ok=True)

    manifest = {
        "fps": FPS,
        "voice": VOICE,
        "scenes": [],
    }
    cursor_frames = 0
    for s in SCENES:
        out = os.path.join(OUT_DIR, f"scene{s['id']}.mp3")
        print(f"Generating scene {s['id']} ({s['title']})...")
        await tts_one(s["text"], out)
        size = os.path.getsize(out)
        duration_frames = int(s["seconds"] * FPS)
        manifest["scenes"].append({
            "id": s["id"],
            "title": s["title"],
            "audio": f"audio/scene{s['id']}.mp3",
            "from": cursor_frames,
            "durationInFrames": duration_frames,
            "seconds": s["seconds"],
            "text": s["text"],
            "audioBytes": size,
        })
        cursor_frames += duration_frames
    manifest["totalFrames"] = cursor_frames
    manifest["totalSeconds"] = cursor_frames / FPS

    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    print(f"\nManifest written: {MANIFEST}")
    print(f"Total: {cursor_frames} frames = {cursor_frames / FPS:.1f}s")


if __name__ == "__main__":
    asyncio.run(main())
