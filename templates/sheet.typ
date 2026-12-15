#let data = json(sys.inputs.data)
#set page(width: 297mm, height: auto, margin: 10mm, fill: white)
#set text(font: ("Inter", "Libertinus Serif"), size: 8pt, fill: rgb("#222222"))

#let tag(id) = box(fill: rgb("#222222"), inset: (x: 5pt, y: 3pt), radius: 2pt, text(fill: white, weight: 700, size: 10pt, id))
#let cell(body) = block(width: 100%, stroke: 0.5pt + rgb("#DDDDDD"), radius: 3pt, inset: 7pt, breakable: false, body)

// Largest size up to `max` at which `string` fits the available width.
#let fit(string, max, ..style) = layout(size => {
  let w = measure(text(size: max, ..style, string)).width
  text(size: if w > size.width { max * (size.width / w) } else { max }, ..style, string)
})

#if data.kind == "logos" {
  grid(columns: (1fr,) * data.columns, gutter: 4mm, ..data.items.map(i => cell[
    #tag(i.id) #h(3pt) #i.label
    #v(2pt)
    #image(i.image, width: 100%)
  ]))
} else if data.kind == "fonts" {
  grid(columns: (1fr,) * data.columns, gutter: 4mm, ..data.items.map(i => cell[
    #tag(i.id) #h(3pt) #i.family
    #block(height: 46pt, width: 100%, align(horizon, fit(data.text, 32pt, font: i.family, weight: data.weight)))
    #if data.tagline != "" { text(font: i.family, size: 10pt, data.tagline) }
  ]))
} else {
  stack(spacing: 5mm, ..data.items.map(i => cell[
    #tag(i.id) #h(3pt) #text(size: 11pt, weight: 700, i.name) #h(1fr) primary on background #i.contrast:1
    #v(3pt)
    #grid(columns: (70mm, 1fr), gutter: 4mm,
      block(width: 100%, height: 36mm, fill: rgb(i.bg), stroke: 0.5pt + rgb("#DDDDDD"), inset: 4mm,
        align(center + horizon, if "image" in i { image(i.image, height: 26mm, width: 60mm, fit: "contain") } else {
          fit(data.text, 30pt, weight: 700, fill: rgb(i.fg))
        })),
      grid(columns: (1fr,) * i.colors.len(), ..i.colors.map(c =>
        block(width: 100%, height: 36mm, fill: rgb(c.hex), stroke: 0.5pt + rgb("#DDDDDD"), inset: 3mm, align(bottom,
          text(fill: rgb(c.ink))[*#c.role* \ #c.at("name", default: "") \ #c.hex])))),
    )
  ]))
}
