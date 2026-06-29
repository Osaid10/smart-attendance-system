import React from "react";
import {
  AbsoluteFill,
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { BackgroundGradient } from "../components/BackgroundGradient";
import { theme } from "../theme";

const timelineEvents = [
  { at: 60, label: "Teacher clicks Start", color: theme.gold },
  { at: 120, label: "Beep  (3s)", color: theme.amber },
  { at: 150, label: "Beep  (2s)", color: theme.amber },
  { at: 180, label: "Beep  (1s)", color: theme.amber },
  { at: 210, label: "Virtual flash", color: theme.goldBright },
  { at: 240, label: "Snapshot 01:00", color: theme.cyan },
  { at: 360, label: "Snapshot 02:00", color: theme.cyan },
  { at: 480, label: "Tally at 60% rule", color: theme.green },
];

const tallyStudents = [
  { name: "Ali", seen: 9, total: 10, present: true },
  { name: "Sara", seen: 8, total: 10, present: true },
  { name: "Umar", seen: 4, total: 10, present: false },
];

export const Scene5LiveCamera: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const titleProgress = spring({ frame, fps, from: 0, to: 1, config: { damping: 16 } });

  // Flash burst around frame 210
  const flash = interpolate(
    frame,
    [200, 215, 230],
    [0, 0.55, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  // Pulsing LIVE dot
  const pulse = 0.55 + 0.45 * Math.abs(Math.sin((frame / fps) * 2.4));

  // Recording timer text
  const elapsedSec = Math.max(0, Math.floor((frame - 60) / fps));
  const mm = String(Math.floor(elapsedSec / 60)).padStart(2, "0");
  const ss = String(elapsedSec % 60).padStart(2, "0");

  return (
    <AbsoluteFill>
      <BackgroundGradient />
      <AbsoluteFill
        style={{
          padding: 100,
          flexDirection: "column",
          gap: 30,
          fontFamily: theme.fontStack,
        }}
      >
        <div style={{ opacity: titleProgress }}>
          <div
            style={{
              fontSize: 32,
              color: theme.gold,
              fontWeight: 600,
              marginBottom: 12,
              letterSpacing: 4,
              textTransform: "uppercase",
            }}
          >
            Live Camera Workflow
          </div>
          <div
            style={{
              fontSize: 60,
              fontWeight: 800,
              color: theme.textPrimary,
              lineHeight: 1.1,
            }}
          >
            RTSP stream, countdown beep, snapshot every minute
          </div>
        </div>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1.3fr 1fr",
            gap: 40,
            flex: 1,
            alignItems: "stretch",
          }}
        >
          {/* Left: camera viewport mock */}
          <div
            style={{
              position: "relative",
              background: "#0a0e18",
              border: `2px solid ${theme.gold}55`,
              borderRadius: theme.radiusLg,
              overflow: "hidden",
              minHeight: 520,
              display: "flex",
              flexDirection: "column",
            }}
          >
            {/* scanline grid */}
            <AbsoluteFill
              style={{
                background:
                  "repeating-linear-gradient(0deg, rgba(255,255,255,0.04) 0 1px, transparent 1px 40px), repeating-linear-gradient(90deg, rgba(255,255,255,0.04) 0 1px, transparent 1px 40px)",
              }}
            />
            {/* faint silhouettes */}
            <AbsoluteFill
              style={{
                background:
                  "radial-gradient(circle at 30% 60%, rgba(212,168,67,0.18) 0 80px, transparent 120px), radial-gradient(circle at 55% 55%, rgba(212,168,67,0.18) 0 80px, transparent 120px), radial-gradient(circle at 78% 60%, rgba(212,168,67,0.18) 0 80px, transparent 120px)",
              }}
            />

            {/* bounding boxes */}
            {[30, 55, 78].map((leftPct, i) => {
              const p = spring({
                frame: Math.max(0, frame - 90 - i * 10),
                fps,
                from: 0,
                to: 1,
                config: { damping: 14 },
              });
              return (
                <div
                  key={i}
                  style={{
                    position: "absolute",
                    left: `calc(${leftPct}% - 70px)`,
                    top: `calc(50% - 80px)`,
                    width: 140,
                    height: 160,
                    border: `3px solid ${theme.green}`,
                    borderRadius: 10,
                    opacity: p,
                    boxShadow: `0 0 20px ${theme.green}88`,
                  }}
                >
                  <div
                    style={{
                      position: "absolute",
                      top: -28,
                      left: -2,
                      background: theme.green,
                      color: "#0a0e18",
                      fontSize: 14,
                      fontWeight: 800,
                      padding: "2px 8px",
                      borderRadius: 4,
                      fontFamily: theme.fontMono,
                    }}
                  >
                    {["ALI", "SARA", "UMAR"][i]}
                  </div>
                </div>
              );
            })}

            {/* top HUD */}
            <div
              style={{
                position: "absolute",
                top: 18,
                left: 18,
                right: 18,
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                zIndex: 2,
              }}
            >
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 10,
                  background: "rgba(0,0,0,0.5)",
                  padding: "6px 12px",
                  borderRadius: 8,
                }}
              >
                <div
                  style={{
                    width: 12,
                    height: 12,
                    borderRadius: "50%",
                    background: theme.red,
                    opacity: pulse,
                    boxShadow: `0 0 10px ${theme.red}`,
                  }}
                />
                <div
                  style={{
                    color: theme.textPrimary,
                    fontWeight: 700,
                    fontSize: 18,
                    letterSpacing: 2,
                    fontFamily: theme.fontMono,
                  }}
                >
                  LIVE
                </div>
              </div>
              <div
                style={{
                  color: theme.textPrimary,
                  fontFamily: theme.fontMono,
                  fontSize: 18,
                  background: "rgba(0,0,0,0.5)",
                  padding: "6px 12px",
                  borderRadius: 8,
                }}
              >
                {mm}:{ss}
              </div>
            </div>

            {/* bottom HUD */}
            <div
              style={{
                position: "absolute",
                bottom: 18,
                left: 18,
                right: 18,
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                color: theme.textMuted,
                fontFamily: theme.fontMono,
                fontSize: 16,
              }}
            >
              <div>IMOU · rtsp://…/cam/realmonitor</div>
              <div>1920 × 1080 · rot 180°</div>
            </div>

            {/* virtual flash overlay */}
            <AbsoluteFill
              style={{
                background: "#fdf8f0",
                opacity: flash,
                pointerEvents: "none",
              }}
            />
          </div>

          {/* Right: event timeline + tally */}
          <div style={{ display: "flex", flexDirection: "column", gap: 24 }}>
            <div
              style={{
                background: theme.bgPanel,
                border: `1px solid ${theme.gold}33`,
                borderRadius: theme.radiusLg,
                padding: 24,
              }}
            >
              <div
                style={{
                  fontSize: 18,
                  color: theme.gold,
                  fontWeight: 700,
                  letterSpacing: 3,
                  textTransform: "uppercase",
                  marginBottom: 14,
                }}
              >
                Event Timeline
              </div>
              <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
                {timelineEvents.map((e, i) => {
                  const active = frame >= e.at;
                  const p = spring({
                    frame: Math.max(0, frame - e.at),
                    fps,
                    from: 0,
                    to: 1,
                    config: { damping: 14 },
                  });
                  return (
                    <div
                      key={i}
                      style={{
                        display: "flex",
                        alignItems: "center",
                        gap: 14,
                        opacity: active ? 1 : 0.25,
                        transform: `translateX(${(1 - p) * 10}px)`,
                      }}
                    >
                      <div
                        style={{
                          width: 14,
                          height: 14,
                          borderRadius: "50%",
                          background: active ? e.color : "#ffffff22",
                          boxShadow: active ? `0 0 14px ${e.color}` : "none",
                        }}
                      />
                      <div
                        style={{
                          color: active ? theme.textPrimary : theme.textMuted,
                          fontSize: 20,
                          fontFamily: theme.fontMono,
                        }}
                      >
                        {e.label}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* tally */}
            <div
              style={{
                background: theme.bgPanel,
                border: `1px solid ${theme.green}44`,
                borderRadius: theme.radiusLg,
                padding: 24,
                opacity: spring({
                  frame: Math.max(0, frame - 460),
                  fps,
                  from: 0,
                  to: 1,
                  config: { damping: 14 },
                }),
              }}
            >
              <div
                style={{
                  fontSize: 18,
                  color: theme.green,
                  fontWeight: 700,
                  letterSpacing: 3,
                  textTransform: "uppercase",
                  marginBottom: 12,
                }}
              >
                60% Appearance Tally
              </div>
              {tallyStudents.map((s, i) => {
                const p = spring({
                  frame: Math.max(0, frame - 470 - i * 12),
                  fps,
                  from: 0,
                  to: 1,
                  config: { damping: 14 },
                });
                const pct = (s.seen / s.total) * 100;
                return (
                  <div
                    key={i}
                    style={{
                      display: "flex",
                      alignItems: "center",
                      gap: 14,
                      marginTop: 10,
                      opacity: p,
                    }}
                  >
                    <div
                      style={{
                        width: 72,
                        color: theme.textPrimary,
                        fontSize: 20,
                        fontWeight: 700,
                      }}
                    >
                      {s.name}
                    </div>
                    <div
                      style={{
                        flex: 1,
                        height: 14,
                        background: "#ffffff14",
                        borderRadius: 7,
                        overflow: "hidden",
                      }}
                    >
                      <div
                        style={{
                          height: "100%",
                          width: `${pct * p}%`,
                          background: s.present ? theme.green : theme.red,
                        }}
                      />
                    </div>
                    <div
                      style={{
                        width: 120,
                        textAlign: "right",
                        fontFamily: theme.fontMono,
                        fontSize: 18,
                        color: s.present ? theme.green : theme.red,
                        fontWeight: 800,
                      }}
                    >
                      {s.seen}/{s.total} {s.present ? "✓" : "✗"}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        {/* Figure callout */}
        <div
          style={{
            opacity: spring({
              frame: Math.max(0, frame - 520),
              fps,
              from: 0,
              to: 1,
              config: { damping: 14 },
            }),
            display: "flex",
            justifyContent: "center",
          }}
        >
          <Img
            src={staticFile("figures/fig_live_capture.png")}
            style={{
              maxHeight: 150,
              maxWidth: "70%",
              objectFit: "contain",
              borderRadius: theme.radiusSm,
              background: "#fdf8f0",
              padding: 10,
            }}
          />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
