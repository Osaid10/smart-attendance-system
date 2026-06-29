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

const stages = [
  { label: "Detect", sub: "MTCNN", color: "#3b82f6" },
  { label: "Filter", sub: "Quality (FFT)", color: "#8b5cf6" },
  { label: "Embed", sub: "FaceNet 512-d", color: "#ec4899" },
  { label: "Project", sub: "Head 128-d", color: "#f59e0b" },
  { label: "Match", sub: "L2 + Hungarian", color: "#22c55e" },
];

export const Scene4Pipeline: React.FC = () => {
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
            Recognition Pipeline
          </div>
          <div
            style={{
              fontSize: 60,
              fontWeight: 800,
              color: theme.textPrimary,
              lineHeight: 1.1,
            }}
          >
            From classroom photo to recognised faces in five stages
          </div>
        </div>

        {/* Pipeline visualization */}
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            gap: 12,
            marginTop: 30,
          }}
        >
          {stages.map((s, i) => {
            const stageFrame = Math.max(0, frame - 30 - i * 30);
            const p = spring({
              frame: stageFrame,
              fps,
              from: 0,
              to: 1,
              config: { damping: 12, stiffness: 100 },
            });
            const isActive = frame >= 30 + i * 30 && frame < 30 + (i + 1) * 30 + 60;
            return (
              <React.Fragment key={i}>
                <div
                  style={{
                    flex: 1,
                    opacity: p,
                    transform: `scale(${0.7 + 0.3 * p})`,
                    background: theme.bgPanel,
                    border: `2px solid ${isActive ? s.color : `${s.color}44`}`,
                    borderRadius: theme.radiusMd,
                    padding: 28,
                    minHeight: 180,
                    display: "flex",
                    flexDirection: "column",
                    justifyContent: "center",
                    alignItems: "center",
                    gap: 8,
                    boxShadow: isActive ? `0 0 60px ${s.color}66` : "none",
                  }}
                >
                  <div
                    style={{
                      fontSize: 22,
                      color: s.color,
                      fontWeight: 700,
                      textTransform: "uppercase",
                      letterSpacing: 2,
                    }}
                  >
                    {`Step ${i + 1}`}
                  </div>
                  <div
                    style={{
                      fontSize: 38,
                      fontWeight: 800,
                      color: theme.textPrimary,
                    }}
                  >
                    {s.label}
                  </div>
                  <div
                    style={{
                      fontSize: 20,
                      color: theme.textSecondary,
                      fontFamily: theme.fontMono,
                    }}
                  >
                    {s.sub}
                  </div>
                </div>
                {i < stages.length - 1 && (
                  <div
                    style={{
                      fontSize: 36,
                      color: theme.gold,
                      opacity: p,
                    }}
                  >
                    →
                  </div>
                )}
              </React.Fragment>
            );
          })}
        </div>

        {/* Pipeline figure callout */}
        <div
          style={{
            opacity: spring({
              frame: Math.max(0, frame - 240),
              fps,
              from: 0,
              to: 1,
              config: { damping: 14 },
            }),
            background: theme.bgPanelStrong,
            borderRadius: theme.radiusLg,
            padding: 24,
            display: "flex",
            justifyContent: "center",
            marginTop: 20,
          }}
        >
          <Img
            src={staticFile("figures/fig_pipeline.png")}
            style={{
              maxHeight: 220,
              maxWidth: "90%",
              objectFit: "contain",
              borderRadius: theme.radiusSm,
              background: "#fdf8f0",
              padding: 12,
            }}
          />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
