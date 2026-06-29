import React from "react";
import { AbsoluteFill } from "remotion";
import { theme } from "../theme";

/**
 * Subtle radial-gradient backdrop that matches the frontend's dark theme.
 * Used as the base layer of every scene so transitions feel consistent.
 */
export const BackgroundGradient: React.FC = () => {
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse at 30% 20%, ${theme.bgMid} 0%, ${theme.bgDeep} 60%, #050508 100%)`,
      }}
    >
      {/* Faint diagonal sheen for visual interest */}
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(135deg, rgba(212,168,67,0.04) 0%, rgba(128,0,32,0.04) 50%, rgba(255,255,255,0) 100%)",
        }}
      />
    </AbsoluteFill>
  );
};
