// Brand guidelines. Data comes from scripts/build_document.py as JSON.
#let d = json(sys.inputs.data)
#let font(role) = d.fonts.filter(f => f.role == role).first()
#let heading-font = (font("heading").family, "Libertinus Serif")
#let body-font = (font("body").family, "Libertinus Serif")
#let strong-c = rgb(d.strong)
#let light-c = rgb(d.light)
#let grey = rgb("#6B6B6B")
#let rule = 0.5pt + rgb("#D9D9D9")
#let asset(path, ..a) = image(d.assets + "/" + path, ..a)

#let footer(fill) = context {
  set text(size: 8pt, fill: fill)
  grid(columns: (1fr, auto), [#d.name brand guidelines, version #d.version],
    [Page #counter(page).display() of #counter(page).final().first()])
}

#set document(title: d.name + " brand guidelines", date: none)
#set page(paper: "a4", margin: (x: 22mm, top: 22mm, bottom: 24mm), footer: footer(grey))
#set text(font: body-font, size: 10pt, fill: rgb("#1F1F1F"))
#set par(leading: 0.7em, justify: false)
#show heading: set text(font: heading-font, fill: strong-c)
#show heading.where(level: 1): it => { pagebreak(weak: true); text(size: 24pt, it.body); v(6mm) }
#show heading.where(level: 2): it => block(above: 8mm, below: 4mm, sticky: true, text(size: 13pt, it.body))

#let panel(bg, height, body) = block(width: 100%, height: height, fill: bg, stroke: rule, radius: 2pt, align(center + horizon, body))
#let caption(body) = text(size: 8.5pt, fill: grey, body)

// Cover
#page(fill: strong-c, footer: footer(rgb(d.reverse)))[
  #set text(fill: rgb(d.reverse))
  #align(center + horizon, {
    asset("transparent/logo-" + (if d.reverse == "#FFFFFF" { "white" } else { "black" }) + ".png", height: 70mm, width: 120mm, fit: "contain")
    v(16mm)
    text(font: heading-font, size: 30pt, weight: 700, d.name)
    if d.at("tagline", default: "") != "" { v(1mm); text(size: 13pt, d.tagline) }
    v(14mm)
    [Brand guidelines \ Version #d.version, #d.date]
  })
]

#let brief = d.at("brief", default: (:))
#if d.at("description", default: "") != "" or brief.len() > 0 [
  = The brand
  #text(size: 12pt, d.at("description", default: ""))
  #for (key, label) in (("audience", "Who it is for"), ("personality", "Personality"), ("avoid", "What it is not")) {
    let v = brief.at(key, default: none)
    if v != none and v.len() > 0 [
      == #label
      #if type(v) == array { v.join(", ") } else { v }
    ]
  }
]

= Logo
This is the official logo. Use the supplied files and do not redraw it.
#v(2mm)
#panel(light-c, 70mm, asset("transparent/logo.png", height: 50mm, width: 130mm, fit: "contain"))
== Approved versions
#grid(columns: (1fr, 1fr, 1fr), column-gutter: 5mm, row-gutter: 2mm,
  panel(strong-c, 36mm, asset("transparent/logo-" + (if d.reverse == "#FFFFFF" { "white" } else { "black" }) + ".png", height: 24mm, width: 40mm, fit: "contain")),
  panel(white, 36mm, asset("transparent/logo-black.png", height: 24mm, width: 40mm, fit: "contain")),
  panel(black, 36mm, asset("transparent/logo-white.png", height: 24mm, width: 40mm, fit: "contain")),
  caption[Reversed, on the primary colour], caption[One colour, black], caption[One colour, white])

#let l = d.logo
== Space and size
#grid(columns: (1fr, 1fr), gutter: 8mm,
  {
    let pad = 9mm
    panel(white, 45mm, box(stroke: (paint: strong-c, thickness: 0.6pt, dash: "dashed"), inset: pad,
      asset("transparent/logo.png", height: 22mm, width: 45mm, fit: "contain")))
  },
  [
    *Clear space.* #l.at("clear_space", default: "Keep a margin of at least a quarter of the logo's height on every side.")

    *Minimum size.* #l.at("min_size", default: "24 px high on screen, 8 mm high in print. Below that, use the icon.")
  ])
== Do not
#let donts = l.at("donts", default: ("Stretch, skew or rotate it", "Change its colours outside the approved versions", "Add shadows, outlines or effects", "Place it on a busy image or a colour it does not stand out from"))
#grid(columns: (1fr, 1fr), column-gutter: 8mm, row-gutter: 3mm, ..donts.map(x => [- #x]))

= Colour
#for c in d.colors {
  block(width: 100%, breakable: false, below: 4mm, grid(columns: (52mm, 1fr), gutter: 6mm,
    block(width: 100%, height: 27mm, fill: rgb(c.hex), stroke: rule, radius: 2pt, inset: 3mm,
      align(bottom, text(fill: rgb(c.ink), weight: 700, c.name))),
    align(horizon, {
      text(weight: 700, upper(c.role.first()) + c.role.slice(1))
      if c.at("use", default: "") != "" [: #c.use]
      v(-1mm)
      grid(columns: (14mm, 1fr), row-gutter: 2mm,
        caption[HEX], c.hex,
        caption[RGB], c.rgb.map(str).join(", "),
        caption[HSL], [#c.hsl.at(0)°, #c.hsl.at(1)%, #c.hsl.at(2)%])
    })))
}
#if d.pairs.len() > 0 [
  == Combinations that read well
  Contrast ratios follow WCAG 2. Pairs marked AA or AAA are safe for body text.
  #v(2mm)
  #grid(columns: (1fr, 1fr), gutter: 3mm, ..d.pairs.map(q =>
    block(width: 100%, fill: rgb(q.bg), stroke: rule, radius: 2pt, inset: 3mm, breakable: false,
      text(fill: rgb(q.fg), size: 9pt)[*#q.text* #h(1fr) #q.ratio:1 #q.level])))
]

= Typography
#for f in d.fonts [
  #block(breakable: false, below: 9mm)[
    #caption[#upper(f.role.first())#f.role.slice(1)#if f.at("use", default: "") != "" [: #f.use]]
    #v(-2mm)
    #text(font: f.family, size: 26pt, weight: f.weights.last(), f.family)
    #v(-3mm)
    #text(font: f.family, size: 12pt, weight: f.weights.first())[ABCDEFGHIJKLMNOPQRSTUVWXYZ \ abcdefghijklmnopqrstuvwxyz \ 0123456789 & ! ? @ \# %]

    #for w in f.weights [#text(font: f.family, weight: w)[Weight #w] #h(5mm)]

    #caption[Font stack: #raw(f.stack)]
  ]
]
#let scale = d.at("type_scale", default: (
  (name: "Title", role: "heading", px: 40), (name: "Heading", role: "heading", px: 28),
  (name: "Subheading", role: "heading", px: 20), (name: "Body", role: "body", px: 16), (name: "Small", role: "body", px: 13)))
#block(breakable: false, width: 100%)[
  == Type scale
  #for s in scale {
    let f = font(s.role)
    block(width: 100%, below: 3mm, grid(columns: (34mm, 1fr), align: horizon, caption[#s.name, #s.px px],
      text(font: f.family, size: s.px * 0.75pt, weight: if s.role == "heading" { f.weights.last() } else { f.weights.first() }, d.name)))
  }
]

= Files
Everything below is in the brand folder, under `logo/`. Fonts are in `fonts/` with their licences, and colours in `colors/` as CSS and JSON.
#v(2mm)
#let purpose = (
  svg: "Vector, scales to any size", transparent: "Transparent background, for layouts and documents",
  square: "1:1, for profile pictures", social: "16:9 banner and link preview image", icons: "Favicons and app icons")
#table(columns: (1fr, 1fr), stroke: (x: none, y: rule), inset: (x: 0pt, y: 5pt),
  ..d.files.map(f => (raw(f), caption(purpose.at(f.split("/").first(), default: "")))).flatten())
