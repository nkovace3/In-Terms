import { ImageResponse } from "next/og";
import { DEFAULT_PERSONAL_COLOR } from "@/lib/colors";

// The preview card shown when the site link is pasted into LinkedIn, Slack,
// iMessage, etc. Rendered from code at build time (statically cached), so
// changing the copy here is all it takes to update it.
export const alt =
  "In Terms — news explained in the language of what you already follow";
export const size = { width: 1200, height: 630 };
export const contentType = "image/png";

export default function Image() {
  return new ImageResponse(
    (
      <div
        style={{
          width: "100%",
          height: "100%",
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          padding: "0 96px",
          background: "#0a0a0a",
          color: "#fafafa",
        }}
      >
        <div
          style={{
            display: "flex",
            fontSize: 132,
            fontWeight: 700,
            letterSpacing: "-0.04em",
          }}
        >
          In&nbsp;<span style={{ color: DEFAULT_PERSONAL_COLOR }}>Terms</span>
        </div>

        <div
          style={{
            display: "flex",
            marginTop: 24,
            fontSize: 44,
            lineHeight: 1.3,
            color: "#a3a3a3",
            maxWidth: 900,
          }}
        >
          News explained in the language of what you already follow.
        </div>

        <div style={{ display: "flex", marginTop: 56, gap: 16, fontSize: 28 }}>
          <div
            style={{
              display: "flex",
              padding: "12px 24px",
              borderRadius: 999,
              border: "2px solid #404040",
              color: "#d4d4d4",
            }}
          >
            A Senate vote
          </div>
          <div style={{ display: "flex", alignItems: "center", color: "#737373" }}>
            →
          </div>
          <div
            style={{
              display: "flex",
              padding: "12px 24px",
              borderRadius: 999,
              background: DEFAULT_PERSONAL_COLOR,
              color: "#0a0a0a",
              fontWeight: 600,
            }}
          >
            in terms of the NBA
          </div>
        </div>
      </div>
    ),
    { ...size }
  );
}
