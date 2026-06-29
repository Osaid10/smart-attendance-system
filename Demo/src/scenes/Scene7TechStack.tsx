import React from "react";
import {
  AbsoluteFill,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { BackgroundGradient } from "../components/BackgroundGradient";
import { theme } from "../theme";

const stack = [
  { name: "React", icon: "⚛️", color: "#61dafb" },
  { name: "Node", icon: "🟢", color: "#8cc84b" },
  { name: "TypeScript", icon: "📘", color: "#3178c6" },
  { name: "Prisma", icon: "🗄️", color: "#2d3748" },
  { name: "FastAPI", icon: "⚡", color: "#009688" },
  { name: "TensorFlow", icon: "🧠", color: "#ff6f00" },
];

const deferred = [
  {
    name: "Knowledge Distillation",
    sub: "Smaller student model, faster inference",
    color: theme.cyan,
  },
  {
    name: "StyleGAN Enrichment",
    sub: "Synthetic pose + lighting variants",
    color: theme.amber,
  },
  {
    name: "Masked-Face Support",
    sub: "Robustness to partial occlusion",
    color: theme.maroonBright,
  },
];

export const Scene7TechStack: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const titleProgress = spring({ frame, fps, from: 0, to: 1, config: { damping: 16 } });

  return (
    <AbsoluteFill>
      <BackgroundGradient />
      <AbsoluteFill
        style={{
          padding: 100,
          flexDirection: "column",
          gap: 40,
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
            Stack &amp; Future Work
          </div>
          <div
            style={{
              fontSize: 56,
              fontWeight: 800,
              color: theme.textPrimary,
              lineHeight: 1.1,
            }}
          >
            Built on a modern TypeScript + Python stack
          </div>
        </div>

        {/* Stack pills */}
        <div
          style={{
            display: "flex",
            flexWrap: "wrap",
            gap: 20,
            justifyContent: "center",
            marginTop: 10,
          }}
        >
          {stack.map((s, i) => {
            const p = spring({
              frame: Math.max(0, frame - 20 - i * 10),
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
                  background: theme.bgPanel,
                  border: `1px solid ${s.color}55`,
                  borderRadius: 100,
                  padding: "16px 28px",
                  opacity: p,
                  transform: `translateY(${(1 - p) * 20}px) scale(${0.9 + 0.1 * p})`,
                  boxShadow: `0 0 24px ${s.color}22`,
                }}
              >
                <div style={{ fontSize: 36 }}>{s.icon}</div>
                <div
                  style={{
                    fontSize: 28,
                    fontWeight: 700,
                    color: theme.textPrimary,
                  }}
                >
                  {s.name}
                </div>
              </div>
            );
          })}
        </div>

        {/* Deferred items heading */}
        <div
          style={{
            marginTop: 20,
            opacity: spring({
              frame: Math.max(0, frame - 150),
              fps,
              from: 0,
              to: 1,
              config: { damping: 14 },
            }),
          }}
        >
          <div
            style={{
              fontSize: 24,
              color: theme.gold,
              fontWeight: 600,
              letterSpacing: 3,
              textTransform: "uppercase",
              marginBottom: 10,
            }}
          >
            Deferred — ready to unlock
          </div>
        </div>

        {/* Deferred cards */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 1fr 1fr",
            gap: 28,
            flex: 1,
            alignItems: "stretch",
          }}
        >
          {deferred.map((d, i) => {
            const p = spring({
              frame: Math.max(0, frame - 170 - i * 18),
              fps,
              from: 0,
              to: 1,
              config: { damping: 14 },
            });
            return (
              <div
                key={i}
                style={{
                  background: theme.bgPanel,
                  border: `1px solid ${d.color}55`,
                  borderRadius: theme.radiusLg,
                  padding: 32,
                  display: "flex",
                  flexDirection: "column",
                  gap: 14,
                  opacity: p,
                  transform: `translateY(${(1 - p) * 30}px)`,
                  position: "relative",
                  overflow: "hidden",
                }}
              >
                <div
                  style={{
                    position: "absolute",
                    top: 0,
                    left: 0,
                    right: 0,
                    height: 4,
                    background: `linear-gradient(90deg, ${d.color}, ${d.color}00)`,
                  }}
                />
                <div
                  style={{
                    fontSize: 20,
                    color: d.color,
                    fontWeight: 700,
                    letterSpacing: 2,
                    textTransform: "uppercase",
                    fontFamily: theme.fontMono,
                  }}
                >
                  Tier 3 · {String(i + 1).padStart(2, "0")}
                </div>
                <div
                  style={{
                    fontSize: 32,
                    fontWeight: 800,
                    color: theme.textPrimary,
                    lineHeight: 1.15,
                  }}
                >
                  {d.name}
                </div>
                <div
                  style={{
                    fontSize: 20,
                    color: theme.textSecondary,
                    lineHeight: 1.3,
                  }}
                >
                  {d.sub}
                </div>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
