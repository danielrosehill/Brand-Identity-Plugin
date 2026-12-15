---
name: start-brand
description: "Start a brand identity for a project: capture name, brief and style, create the brand folder, and run the steps from logo to guidelines."
---

# Start a brand identity

1. Read `${CLAUDE_PLUGIN_ROOT}/references/brand-folder.md` for the folder layout and `brand.json` fields.
2. If the brand folder already has a `brand.json`, read it and continue from the first step below that is
   not done.
3. Take what the user already said (name, what it is, audience, personality, things to avoid, logo idea,
   colours they like). If working inside a project, read its README for the rest. Ask only for a missing
   name or purpose, in one message.
4. Create the folder and write `brand.json` with `name`, `slug`, `tagline`, `description` and `brief`.
   Leave out anything undecided. Do not invent a tagline without saying it is a suggestion.

## The steps

| Step | Skill | Decision recorded in brand.json |
| --- | --- | --- |
| Logo ideas | `logo-concepts` | `logo.master`, `logo.icon` |
| Typeface for the name | `font-explorer` | the `heading` font |
| Colours | `color-explorer` | `colors` |
| Font stack | `font-stack` | `fonts` |
| Logo versions | `logo-versions` | none, generates `logo/final/` |
| Guidelines PDF | `brand-document` | `version` |
| Shareable folder | `brand-package` | none, generates `dist/` |

The order is flexible: a user who already has a logo or colours starts further down. For a wordmark,
choose the font before the logo. Stop for the user's choice after each exploration step (logo, font,
colours). Run the last three together once everything is decided.
