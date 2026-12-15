#let d = json(sys.inputs.data)
#set page(width: d.w * 1pt, height: d.h * 1pt, margin: 0pt, fill: rgb(d.bg))
// The logo fits a box of 60% x 45% of the banner; a wide wordmark is limited by width.
#let height = calc.min(d.h * 0.45, d.w * 0.6 / d.ratio)
#align(center + horizon, {
  image(d.logo, height: height * 1pt)
  if d.tagline != "" {
    v(d.h * 0.05pt)
    text(font: (d.font, "Libertinus Serif"), size: d.h * 0.045pt, fill: rgb(d.ink), d.tagline)
  }
})
