// Visual theme — derived from the frontend's maroon + gold + navy palette
// (see frontend/src/index.css), tweaked for video legibility on a dark backdrop.
export const theme = {
  // Backgrounds (dark navy gradient family)
  bgDeep: "#060a14",
  bgMid: "#0c1424",
  bg: "#142038",
  bgPanel: "rgba(255, 255, 255, 0.06)",
  bgPanelStrong: "rgba(255, 255, 255, 0.12)",

  // Brand
  maroon: "#800020",
  maroonBright: "#9b1535",
  gold: "#D4A843",
  goldBright: "#E0BE6A",

  // Accents
  green: "#22c55e",
  red: "#ef4444",
  amber: "#f59e0b",
  cyan: "#06b6d4",

  // Text
  textPrimary: "#f8fafc",
  textSecondary: "#cbd5e1",
  textMuted: "#94a3b8",

  // Radius / spacing
  radiusLg: 24,
  radiusMd: 16,
  radiusSm: 8,

  // Type
  fontStack:
    'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif',
  fontMono:
    'ui-monospace, "Cascadia Mono", "Consolas", monospace',
};
