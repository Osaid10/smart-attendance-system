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

const headline = [
  { value: "14", label: "classroom photos" },
  { value: "243", label: "faces" },
  { value: "113", label: "enrolled students" },
];

const secondary = [
  { value: "11 / 14", label: "photos at 100%", color: theme.green },
  { value: "1.76 s", label: "median / photo", color: theme.cyan },
  { value: "0", label: "false positives", color: theme.goldBright },
];

export const Scene6Results: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const titleProgress = spring({ frame, fps, from: 0, to: 1, config: { damping: 16 } });

  // Bar chart growth (baseline vs production)
  const barStart = 180;
  const baselineH = interpolate(
    frame,
    [barStart, barStart + 40],
    [0, 0.86],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  const prodH = interpolate(
    frame,
    [barStart + 20, barStart + 70],
    [0, 0.947],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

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
            Results
          </div>
          <div
            style={{
              fontSize: 60,
              fontWeight: 800,
              color: theme.textPrimary,
              lineHeight: 1.1,
            }}
          >
            94.7% recognition on unseen classroom photos
          </div>
        </div>

        {/* Headline tiles */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 1fr 1fr",
            gap: 24,
          }}
        >
          {headline.map((s, i) => {
            const p = spring({
              frame: Math.max(0, frame - 20 - i * 15),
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
                  border: `1px solid ${theme.gold}33`,
                  borderRadius: theme.radiusLg,
                  padding: 28,
                  opacity: p,
                  transform: `translateY(${(1 - p) * 30}px)`,
                }}
              >
                <div
                  style={{
                    fontSize: 72,
                    fontWeight: 900,
                    color: theme.goldBright,
                    lineHeight: 1,
                  }}
                >
                  {s.value}
                </div>
                <div
                  style={{
                    fontSize: 22,
                    color: theme.textSecondary,
                    marginTop: 6,
                  }}
                >
                  {s.label}
                </div>
              </div>
            );
          })}
        </div>

        {/* Bar chart + figure */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 1.2fr",
            gap: 30,
            flex: 1,
            alignItems: "stretch",
          }}
        >
          <div
            style={{
              background: theme.bgPanel,
              border: `1px solid rgba(255,255,255,0.08)`,
              borderRadius: theme.radiusLg,
              padding: 28,
              display: "flex",
              flexDirection: "column",
            }}
          >
            <div
              style={{
                fontSize: 18,
                color: theme.gold,
                fontWeight: 700,
                letterSpacing: 3,
                textTransform: "uppercase",
                marginBottom: 12,
              }}
            >
              Baseline vs Production
            </div>
            <div
              style={{
                flex: 1,
                display: "flex",
                alignItems: "flex-end",
                justifyContent: "space-around",
                gap: 40,
                paddingBottom: 20,
              }}
            >
              {[
                { h: baselineH, label: "Baseline", value: "86.0%", color: theme.textMuted },
                { h: prodH, label: "Production", value: "94.7%", color: theme.green },
              ].map((b, i) => (
                <div
                  key={i}
                  style={{
                    display: "flex",
                    flexDirection: "column",
                    alignItems: "center",
                    gap: 10,
                    width: 140,
                  }}
                >
                  <div
                    style={{
                      color: theme.textPrimary,
                      fontWeight: 800,
                      fontSize: 26,
                      fontFamily: theme.fontMono,
                    }}
                  >
                    {b.value}
                  </div>
                  <div
                    style={{
                      width: "100%",
                      height: 260,
                      display: "flex",
                      alignItems: "flex-end",
                    }}
                  >
                    <div
                      style={{
                        width: "100%",
                        height: `${b.h * 100}%`,
                        background: `linear-gradient(180deg, ${b.color}, ${b.color}88)`,
                        borderRadius: "8px 8px 0 0",
                        boxShadow: `0 0 24px ${b.color}55`,
                      }}
                    />
                  </div>
                  <div
                    style={{
                      color: theme.textSecondary,
                      fontSize: 20,
                      fontWeight: 600,
                    }}
                  >
                    {b.label}
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div
            style={{
              background: theme.bgPanelStrong,
              borderRadius: theme.radiusLg,
              padding: 20,
              opacity: spring({
                frame: Math.max(0, frame - 280),
                fps,
                from: 0,
                to: 1,
                config: { damping: 14 },
              }),
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <Img
              src={staticFile("figures/fig_tier_impact.png")}
              style={{
                maxHeight: "100%",
                maxWidth: "100%",
                objectFit: "contain",
                borderRadius: theme.radiusSm,
                background: "#fdf8f0",
                padding: 10,
              }}
            />
          </div>
        </div>

        {/* Secondary tiles */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 1fr 1fr",
            gap: 24,
          }}
        >
          {secondary.map((s, i) => {
            const p = spring({
              frame: Math.max(0, frame - 400 - i * 15),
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
                  border: `1px solid ${s.color}55`,
                  borderRadius: theme.radiusLg,
                  padding: 22,
                  opacity: p,
                  transform: `translateY(${(1 - p) * 20}px)`,
                  display: "flex",
                  alignItems: "baseline",
                  justifyContent: "space-between",
                  gap: 14,
                }}
              >
                <div
                  style={{
                    fontSize: 44,
                    fontWeight: 900,
                    color: s.color,
                    fontFamily: theme.fontMono,
                  }}
                >
                  {s.value}
                </div>
                <div
                  style={{
                    fontSize: 20,
                    color: theme.textSecondary,
                    textAlign: "right",
                  }}
                >
                  {s.label}
                </div>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
