# Colour

Contents: [Roles](#roles) · [Choosing the signature](#choosing-the-signature) · [Grounds and ink](#grounds-and-ink) · [Second, third and charts](#second-third-and-charts) · [Topic colours](#topic-colours) · [The file](#the-file) · [Reading the report](#reading-the-report)

## Roles

A colour without a job gets used everywhere. Each has one:

| In `DESIGN.md` | In CSS | Job |
|---|---|---|
| `primary` | `--brand` | the signature: big areas, one thing people notice. Always this exact value. Only the logo may use a slightly shifted tone where the exact one is too faint on a ground; `bk.py logo` says so |
| `on-primary` | `--on-brand` | text on the signature |
| `light.surface`, `dark.surface` | `--ground` | the page |
| `…on-surface`, `…muted`, `…line` | `--ink`, `--quiet`, `--line` | text, small print, rules |
| `secondary`, `tertiary` | `--second`, `--third` | support |
| `chart.1` to `chart.8` | `--chart-1` … | series in charts; the first is the signature |
| made by the tool | `--brand-text`, `--brand-shape` | the signature shifted just enough to be readable as small text, or as lines, on this ground |

`class="brand-dark"` or `"brand-light"` on any part of a page switches ground, ink, quiet, line and the two shifted tones together.

## Choosing the signature

- Name its source: "the red of a post box". You will describe it better and defend it longer.
- It must differ from the grounds clearly, also in greyscale.
- Strong yellows, limes and light oranges cannot carry small text on paper. That is fine: they are areas with dark text on them. The tool gives the readable tone for words.
- White text on a mid orange, green or sky blue usually fails (about 3:1). Dark text on it usually works and looks less ordinary.
- Try it: `bk.py colours "#e4572e" "#f4efe4" "#1b1512"`.

## Grounds and ink

Choose the light ground on purpose. Pure white is a choice, cream is a habit. Pink ticket paper, pale enamel green, newsprint grey and sky are choices too. The dark ground gets its own hue; near-black with a hint of the signature or its opposite.

Ink is never pure black on a coloured ground: take a very dark tone of the ground's hue. The tool suggests one.

## Second, third and charts

The second is usually far from the signature in hue and different in lightness, so the pair survives in greyscale. The third is a light or earthy helper. Two are enough for most brands: when the user gave two, delete the suggested `tertiary` line, and the kit has no third colour.

Chart colours have to stay apart for colour-blind viewers too. When yours do not, the report prints a set that does. Labels next to the lines are still better than any colour.

## Topic colours

A piece on chilli may be chilli red; a piece on the sea may be green-blue. That is right. The brand asks one thing: the signature stays the only colour of its kind in the piece, and appears once where people look. When a topic colour sits too near the signature, shift the topic colour, not the brand.

## The file

`DESIGN.md` follows Google's open DESIGN.md format, so other tools can read it. Between the two `---` lines:

```yaml
colors:
  primary: "#e4572e"
  light:
    surface: "#f4efe4"
```

Colours stand in quotes. `{colors.primary}` points to another value. Do not add new top-level names; extra colours under `colors:` are fine and become `--name`.

## Reading the report

Contrast is a ratio: 21:1 is black on white. Text needs 4.5:1, big words and shapes 3:1, long reading 7:1. The report names the pair, the ratio and the nearest value that passes. If the nearest value kills the colour, change the ground instead.
