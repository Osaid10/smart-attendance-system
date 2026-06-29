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

export const Scene1Cover: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Logo + title spring in
  const logoY = spring({
    frame,
    fps,
    from: -200,
    to: 0,
    config: { damping: 14, stiffness: 90 },
  });
  const logoOpacity = interpolate(frame, [0, 20], [0, 1], { extrapolateRight: "clamp" });
  const titleProgress = spring({
    frame: Math.max(0, frame - 12),
    fps,
    from: 0,
    to: 1,
    config: { damping: 16, stiffness: 80 },
  });
  const subtitleProgress = spring({
    frame: Math.max(0, frame - 30),
    fps,
    from: 0,
    to: 1,
    config: { damping: 18, stiffness: 70 },
  });

  return (
    <AbsoluteFill>
      <BackgroundGradient />
      <AbsoluteFill
        style={{
          alignItems: "center",
          justifyContent: "center",
          flexDirection: "column",
          gap: 40,
          padding: 120,
        }}
      >
        <Img
          src={staticFile("figures/giki_logo.jpeg")}
          style={{
            width: 220,
            height: 220,
            borderRadius: "50%",
            objectFit: "cover",
            opacity: logoOpacity,
            transform: `translateY(${logoY}px)`,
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
            fontFamily: theme.fontStack,
          }}
        >
          <div
            style={{
              fontSize: 96,
              fontWeight: 900,
              color: theme.textPrimary,
              lineHeight: 1.1,
              letterSpacing: -2,
              background: `linear-gradient(135deg, ${theme.textPrimary} 0%, ${theme.gold} 60%, ${theme.maroonBright} 100%)`,
              WebkitBackgroundClip: "text",
              WebkitTextFillColor: "transparent",
              backgroundClip: "text",
            }}
          >
            Smart Attendance
          </div>
          <div
            style={{
              fontSize: 60,
              fontWeight: 600,
              color: theme.textSecondary,
              marginTop: 8,
              letterSpacing: 0,
            }}
          >
            via Facial Image Recognition
          </div>
        </div>
        <div
          style={{
            opacity: subtitleProgress,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 12,
            fontFamily: theme.fontStack,
            color: theme.textMuted,
          }}
        >
          <div style={{ fontSize: 28, fontWeight: 500, color: theme.gold }}>
            Final Year Project · GIK Institute · April 2026
          </div>
          <div style={{ fontSize: 22 }}>
            Hassaan Ahmed · Osaid Khan Afridi · Saad Khan · Najaf
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
