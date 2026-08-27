import { ImageResponse } from "next/og";

export const alt = "PreCheck — from 58% with three blockers to 100% ready to submit";
export const size = { width: 1200, height: 630 };
export const contentType = "image/png";

export default function OpenGraphImage() {
  return new ImageResponse(
    <div
      style={{
        width: "100%",
        height: "100%",
        display: "flex",
        flexDirection: "column",
        justifyContent: "space-between",
        background: "#f7f8f4",
        color: "#17231f",
        padding: "64px 72px",
        fontFamily: "Arial, sans-serif",
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div style={{ display: "flex", fontSize: 30, fontWeight: 800, letterSpacing: "-1px" }}>PreCheck</div>
        <div
          style={{
            display: "flex",
            border: "2px solid #b7cbc4",
            borderRadius: 999,
            padding: "12px 20px",
            color: "#055f57",
            fontSize: 18,
            fontWeight: 700,
            letterSpacing: "1px",
          }}
        >
          BUILD WHAT MOVES INDIA
        </div>
      </div>

      <div style={{ display: "flex", flexDirection: "column", maxWidth: 1000 }}>
        <div style={{ display: "flex", color: "#08796f", fontSize: 20, fontWeight: 800, letterSpacing: "2px", marginBottom: 22 }}>
          MAHARASHTRA BENEFIT APPLICATION DEMO
        </div>
        <div style={{ display: "flex", fontSize: 66, lineHeight: 1.02, fontWeight: 800, letterSpacing: "-3px" }}>
          Find the rejection before you submit.
        </div>
      </div>

      <div style={{ display: "flex", alignItems: "center", gap: 28 }}>
        <div style={{ display: "flex", alignItems: "baseline", gap: 12 }}>
          <span style={{ color: "#b7432f", fontSize: 54, fontWeight: 800 }}>58%</span>
          <span style={{ color: "#5b6964", fontSize: 22 }}>3 blockers</span>
        </div>
        <span style={{ color: "#08796f", fontSize: 40 }}>→</span>
        <div style={{ display: "flex", alignItems: "baseline", gap: 12 }}>
          <span style={{ color: "#08796f", fontSize: 54, fontWeight: 800 }}>100%</span>
          <span style={{ color: "#5b6964", fontSize: 22 }}>ready to submit</span>
        </div>
        <div style={{ display: "flex", marginLeft: "auto", color: "#5b6964", fontSize: 18 }}>
          Independent prototype · Synthetic data
        </div>
      </div>
    </div>,
    size,
  );
}
