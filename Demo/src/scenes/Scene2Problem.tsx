import React from "react";
import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { BackgroundGradient } from "../components/BackgroundGradient";
import { theme } from "../theme";

const issues = [
  { icon: "⏱️", title: "10 minutes", subtitle: "lost per lecture to roll call" },
  { icon: "❌", title: "Wrong marks", subtitle: "late students mistakenly absent" },
  { icon: "🤝", title: "Proxy attendance", subtitle: "answered for by classmates" },
];

export const Scene2Problem: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const titleProgress = spring({
    frame,
    fps,
    from: 0,
    to: 1,
    config: { damping: 16, stiffness: 90 },
  });

  return (
    <AbsoluteFill>
      <BackgroundGradient />
      <AbsoluteFill
        style={{
          padding: 100,
          flexDirection: "column",
          gap: 60,
          fontFamily: theme.fontStack,
        }}
      >
        <div
          style={{
            opacity: titleProgress,
            transform: `translateY(${20 - titleProgress * 20}px)`,
          }}
        >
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
            The Problem
          </div>
          <div
            style={{
              fontSize: 76,
              fontWeight: 800,
              color: theme.textPrimary,
              lineHeight: 1.1,
              letterSpacing: -2,
              maxWidth: 1500,
            }}
          >
            Manual roll call wastes time, gets students wrong,
            and invites <span style={{ color: theme.maroonBright }}>proxy attendance</span>.
          </div>
        </div>
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 1fr 1fr",
            gap: 36,
            marginTop: 60,
          }}
        >
          {issues.map((issue, i) => {
            const itemFrame = Math.max(0, frame - 30 - i * 20);
            const progress = spring({
              frame: itemFrame,
              fps,
              from: 0,
              to: 1,
              config: { damping: 14, stiffness: 80 },
            });
            return (
              <div
                key={i}
                style={{
                  opacity: progress,
                  transform: `translateY(${40 - progress * 40}px)`,
                  background: theme.bgPanel,
                  border: `1px solid rgba(255,255,255,0.08)`,
                  borderRadius: theme.radiusLg,
                  padding: 40,
                  display: "flex",
                  flexDirection: "column",
                  gap: 16,
                  backdropFilter: "blur(20px)",
                }}
              >
                <div style={{ fontSize: 80 }}>{issue.icon}</div>
                <div
                  style={{
                    fontSize: 52,
                    fontWeight: 800,
                    color: theme.textPrimary,
                    lineHeight: 1,
                  }}
                >
                  {issue.title}
                </div>
                <div
                  style={{
                    fontSize: 26,
                    color: theme.textSecondary,
                    lineHeight: 1.3,
                  }}
                >
                  {issue.subtitle}
                </div>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
