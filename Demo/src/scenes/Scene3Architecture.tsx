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

const tiers = [
  {
    name: "Frontend",
    sub: "React + Vite + TypeScript",
    color: "#3b82f6",
    icon: "⚛️",
  },
  {
    name: "Backend",
    sub: "Node + Express + Prisma",
    color: "#22c55e",
    icon: "🛡️",
  },
  {
    name: "AI Service",
    sub: "Python + FastAPI + TF",
    color: "#f59e0b",
    icon: "🧠",
  },
];

export const Scene3Architecture: React.FC = () => {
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
          gap: 50,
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
            Architecture
          </div>
          <div
            style={{
              fontSize: 64,
              fontWeight: 800,
              color: theme.textPrimary,
              lineHeight: 1.1,
            }}
          >
            Three-tier system, role-based access
          </div>
        </div>
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 1fr 1fr",
            gap: 30,
            alignItems: "stretch",
          }}
        >
          {tiers.map((t, i) => {
            const f = Math.max(0, frame - 20 - i * 25);
            const p = spring({ frame: f, fps, from: 0, to: 1, config: { damping: 14 } });
            const sweep = interpolate(f, [0, 30], [0, 1], { extrapolateRight: "clamp" });
            return (
              <div
                key={i}
                style={{
                  opacity: p,
                  transform: `translateY(${40 - p * 40}px)`,
                  background: theme.bgPanel,
                  border: `1px solid ${t.color}55`,
                  borderRadius: theme.radiusLg,
                  padding: 36,
                  display: "flex",
                  flexDirection: "column",
                  gap: 14,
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
                    height: 6,
                    background: `linear-gradient(90deg, transparent, ${t.color}, transparent)`,
                    transform: `translateX(${(sweep - 0.5) * 100}%)`,
                  }}
                />
                <div style={{ fontSize: 64 }}>{t.icon}</div>
                <div
                  style={{
                    fontSize: 42,
                    fontWeight: 800,
                    color: theme.textPrimary,
                  }}
                >
                  {t.name}
                </div>
                <div style={{ fontSize: 24, color: theme.textSecondary }}>{t.sub}</div>
              </div>
            );
          })}
        </div>
        <div
          style={{
            opacity: spring({
              frame: Math.max(0, frame - 120),
              fps,
              from: 0,
              to: 1,
              config: { damping: 14 },
            }),
            display: "flex",
            justifyContent: "center",
            alignItems: "center",
            marginTop: 20,
          }}
        >
          <Img
            src={staticFile("figures/fig_architecture.png")}
            style={{
              maxHeight: 320,
              maxWidth: "92%",
              objectFit: "contain",
              borderRadius: theme.radiusMd,
              background: "#fdf8f0",
              padding: 18,
            }}
          />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
