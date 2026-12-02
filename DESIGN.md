---
name: TextBridge
description: SMS through TextBee, set as a reference manual opened at its section.
colors:
  ink: "#17150f"
  ink-secondary: "#4a4538"
  paper: "#f3efe4"
  leaf: "rgba(255, 253, 246, .86)"
  leaf-solid: "#fffdf6"
  hairline: "#d3ccb8"
  field-border: "#8c846e"
  chrome-yellow: "#f2be00"
  ultramarine: "#2443b5"
  grass: "#4e9a2c"
  teal: "#12898a"
  vermilion: "#d9381e"
  vermilion-slip: "#fde4da"
  tint-send: "#f8e7a6"
  tint-history: "#d5dcf3"
  tint-contacts: "#d3e6c6"
typography:
  page-title:
    fontFamily: "Archivo Narrow, Archivo, Segoe UI, sans-serif"
    fontSize: "3.75rem"
    fontWeight: 700
    lineHeight: 0.95
    letterSpacing: "-0.01em"
  leaf-head:
    fontFamily: "Archivo Narrow, Archivo, Segoe UI, sans-serif"
    fontSize: "1.125rem"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "0.03em"
  lede:
    fontFamily: "Source Serif 4, Georgia, serif"
    fontSize: "1.0625rem"
    fontWeight: 400
    lineHeight: 1.55
  body:
    fontFamily: "Archivo, Segoe UI, system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "Spline Sans Mono, ui-monospace, monospace"
    fontSize: "0.8125rem"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "0.07em"
  data:
    fontFamily: "Spline Sans Mono, ui-monospace, monospace"
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.45
rounded:
  sm: "2px"
  md: "3px"
  tab: "6px"
spacing:
  xs: "0.4rem"
  sm: "0.75rem"
  md: "1.5rem"
  lg: "2.5rem"
components:
  button-primary:
    backgroundColor: "{colors.chrome-yellow}"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.md}"
    padding: "16px 25px"
  button-primary-hover:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
  button-secondary:
    backgroundColor: "{colors.leaf-solid}"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.md}"
    padding: "9px 13px"
  button-danger:
    backgroundColor: "{colors.leaf-solid}"
    textColor: "#a3200a"
    typography: "{typography.label}"
    rounded: "{rounded.md}"
  input:
    backgroundColor: "{colors.leaf-solid}"
    textColor: "{colors.ink}"
    typography: "{typography.body}"
    rounded: "{rounded.md}"
    padding: "11px 14px"
  errata-slip:
    backgroundColor: "{colors.vermilion-slip}"
    textColor: "#5c1407"
    rounded: "{rounded.sm}"
    padding: "9px 12px"
---

# Design System: TextBridge

## Overview

TextBridge is laid out like a boxed-software reference manual lying open at a tabbed section. Every page is a **section board** printed at full strength in its section's hue. The work (forms, previews, tables) sits on **milk-acetate leaves**: slightly translucent sheets with an ink edge and two punched holes along the bound edge. A **stepped tab rail** sticks out from the page's right fore edge, one tab per section. Each tab's height grows with how much that section holds, and the current tab sticks out furthest.

It is an Operate surface. The world supplies type, palette, density and the tab rail. Navigation, inputs, tables and buttons stay standard web controls. Light ground, because it is used on laptops under classroom fluorescents and on a projector.

## Colors

### Primary
- **Chrome Yellow** `#f2be00` is the Send section's board, its primary button, selection and focus halo. Ink text sits on it.

### Secondary
- **Ultramarine** `#2443b5` is the History section's board, with white text on it. It also marks pending status (a half-filled mark) and History reference numbers.
- **Grass** `#4e9a2c` is the Contacts section's board, with ink text on it. It also marks Delivered and the "Done" notice tag.

### Tertiary
- **Vermilion** `#d9381e` is held back for errors only: errata slips, failed and struck status marks, the Errata notice.
- **Teal** `#12898a` is the info notice tag only.

### Neutral
- **Ink** `#17150f` is used for all rules, borders, body text and the top bar.
- **Ink secondary** `#4a4538` is for help text and captions on leaves.
- **Leaf** is translucent milk acetate. **Leaf solid** `#fffdf6` is for inputs.
- **Section tints** (`#f8e7a6`, `#d5dcf3`, `#d3e6c6`) are the ground below each board. Never cream.

### Named Rules
- **One board, one hue.** A page wears exactly one section hue at full strength, and every accent on it (primary button, active filter, focus halo) uses that hue.
- **Vermilion is held out.** It never decorates. If it shows, something failed.

## Typography

- **Page title**: Archivo Narrow 700, caps, 3.75rem max (2.25rem on phones).
- **Leaf heads**: Archivo Narrow 700, caps, 1.125rem.
- **Lede and empty states**: Source Serif 4, a book serif, used only for helper prose.
- **Body and controls**: Archivo 400–600.
- **Labels, numbers, reference numbers, timestamps, phone numbers**: Spline Sans Mono with tabular numerals.

### Named Rules
- **Machine voice in mono.** Mono is for things a machine produced or measured: numbers, IDs, counts, field labels. Never use it for sentences.

## Layout

- Top bar, then the section board (title, lede, optional tally), then the sheet, which pulls up 3.75rem to overlap the board, then the colophon.
- Content max width is 82rem with 2.5rem gutters. Two-column grids (compose 1fr / 30rem; contacts 24rem / 1fr) collapse to one column at 1100px.
- The tab rail is 76px, fixed to the right fore edge. Below 760px it hides and the top nav becomes full-width tabs.
- On phones, History rows stack as blocks (ref and status, date, recipient, message, action).

## Elevation & Depth

Only two levels exist: the board, and the leaf above it. A leaf casts one soft offset shadow (`0 1px 0 rgba(ink,.25), 0 10px 24px -14px rgba(ink,.45)`). Punched holes are flat cut-outs that show the ground. They have no inset shading.

## Shapes

The corner radius is 3px on leaves, inputs and buttons, 2px on slips and tags, and 6px only on the protruding corners of the tabs. Rules are 1.5px ink. Dividers inside leaves are 1px hairlines.

## Components

### Buttons
- **Primary**: section hue background, ink border, mono caps label with an SVG arrow. On hover it inverts to ink.
- **Secondary**: leaf background, ink border. **Danger**: dark vermilion text and border, filled vermilion on hover.
- **Disabled/loading**: hairline fill, with "Sending…" while the form posts.

### Inputs / Fields
Use a solid leaf fill and a 1.5px border. Focus shows an ink outline plus a 3px section-hue halo. An invalid field gets a vermilion border and an errata slip below it.

### Navigation
The top bar uses standard links, and the current one takes the section hue. The tab rail is the signature component.

### Status marks
- **Delivered**: filled grass circle.
- **Queued / Sending / Sent by phone**: half-filled ultramarine circle.
- **Failed / Undelivered**: vermilion circle struck through.
- **Not sent**: hollow ink-secondary circle.

The label text always follows the mark.

### Errata slip
A vermilion-bordered pink slip. It says what went wrong and how to fix it.

## Do's and Don'ts

### Do:
- Keep "submitted" and "delivered" visibly different everywhere.
- Use the section hue for every accent on its page.
- Use mono for every number and ID.

### Don't:
- Don't add a cream or beige page ground.
- Don't nest a boxed panel inside a leaf. Use rules and hairlines instead.
- Don't use vermilion for anything except errors and failures.
- Don't put kicker or eyebrow labels above headings.
- Don't use CSS bevels or embossing on the leaves or holes.
