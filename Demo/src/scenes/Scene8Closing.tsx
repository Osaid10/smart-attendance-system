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

export const Scene8Closing: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const logoProgress = spring({ frame, fps, from: 0, to: 1, config: { damping: 14 } });
  const titleProgress = spring({
    frame: Math.max(0, frame - 10),
    fps,
    from: 0,
    to: 1,
    config: { damping: 16 },
  });
  const teamProgress = spring({
    frame: Math.max(0, frame - 30),
    fps,
    from: 0,
    to: 1,
    config: { damping: 16 },
  });
  const advisorProgress = spring({
    frame: Math.max(0, frame - 60),
    fps,
    from: 0,
    to: 1,
    config: { damping: 16 },
  });
  const footerProgress = spring({
    frame: Math.max(0, frame - 90),
    fps,
    from: 0,
    to: 1,
    config: { damping: 16 },
  });

  // Gentle fade out at end
  const fadeOut = interpolate(
    frame,
    [300, 360],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  return (
    <AbsoluteFill style={{ opacity: fadeOut }}>
      <BackgroundGradient />
      <AbsoluteFill
        style={{
          alignItems: "center",
          justifyContent: "center",
          flexDirection: "column",
          gap: 30,
          padding: 120,
          fontFamily: theme.fontStack,
        }}
      >
        <Img
          src={staticFile("figures/giki_logo.jpeg")}
          style={{
            width: 180,
            height: 180,
            borderRadius: "50%",
            objectFit: "cover",
            opacity: logoProgress,
            transform: `translateY(${(1 - logoProgress) * -50}px)`,
            background: "white",
            padding: 8,
            boxShadow: "0 0 80px rgba(212,168,67,0.25)",
          }}
        />

        <div
          style={{
            opacity: titleProgress,
            transform: `translateY(${20 - titleProgress * 20}px)`,
            textAlign: "center",
          }}
        >
          <div
            style={{
              fontSize: 92,
              fontWeight: 900,
              lineHeight: 1.1,
              letterSpacing: -2,
              background: `linear-gradient(135deg, ${theme.textPrimary} 0%, ${theme.gold} 60%, ${theme.maroonBright} 100%)`,
              WebkitBackgroundClip: "text",
              WebkitTextFillColor: "transparent",
              backgroundClip: "text",
            }}
          >
            Thank You
          </div>
        </div>

        <div
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 14,
            marginTop: 10,
            opacity: teamProgress,
            transform: `translateY(${(1 - teamProgress) * 20}px)`,
          }}
        >
          <div
            style={{
              fontSize: 22,
              color: theme.gold,
              fontWeight: 600,
              letterSpacing: 4,
              textTransform: "uppercase",
            }}
          >
            Built by
          </div>
          <div
            style={{
              fontSize: 38,
              color: theme.textPrimary,
              fontWeight: 700,
              textAlign: "center",
            }}
          >
            Hassaan Ahmed · Osaid Khan Afridi · Saad Khan · Najaf
          </div>
        </div>

        <div
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 10,
            marginTop: 6,
            opacity: advisorProgress,
            transform: `translateY(${(1 - advisorProgress) * 20}px)`,
          }}
        >
          <div
            style={{
              fontSize: 22,
              color: theme.gold,
              fontWeight: 600,
              letterSpacing: 4,
              textTransform: "uppercase",
            }}
          >
            Advised by
          </div>
          <div
            style={{
              fontSize: 30,
              color: theme.textSecondary,
              fontWeight: 600,
              textAlign: "center",
            }}
          >
            Dr. Zaiwar Ali · Dr. Arbab Abdur Rahim
          </div>
        </div>

        <div
          style={{
            marginTop: 20,
            opacity: footerProgress,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 6,
          }}
        >
          <div
            style={{
              fontSize: 26,
              color: theme.textPrimary,
              fontWeight: 700,
              letterSpacing: 1,
            }}
          >
            GIK Institute · April 2026
          </div>
          <div
            style={{
              fontSize: 18,
              color: theme.textMuted,
              letterSpacing: 2,
              marginTop: 4,
            }}
          >
            Final Year Project · Faculty of Computer Science &amp; Electrical Engineering
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
