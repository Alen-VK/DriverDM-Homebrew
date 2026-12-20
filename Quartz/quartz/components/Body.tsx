import { QuartzComponent, QuartzComponentConstructor, QuartzComponentProps } from "./types"

const Body: QuartzComponent = ({ children }: QuartzComponentProps) => {
  return (
    <div id="quartz-body">
      <a
        href="/DriverDM-Homebrew/"
        target="_top"
        style={{
          position: "fixed",
          left: "24px",
          top: "20px",
          zIndex: 250,
          padding: "9px 15px",
          borderRadius: "6px",
          border: "1px solid rgba(196, 28, 44, 0.85)",
          background: "rgba(12, 10, 16, 0.95)",
          color: "#f5f0e6",
          fontFamily: "serif",
          fontSize: "1.05rem",
          letterSpacing: "0.06em",
          textDecoration: "none",
          backdropFilter: "blur(6px)",
        }}
      >
        ← На обложку
      </a>
      {children}
    </div>
  )
}

export default (() => Body) satisfies QuartzComponentConstructor
