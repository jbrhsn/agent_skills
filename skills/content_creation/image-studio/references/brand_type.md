# Type

Contents: [Choose](#choose) · [Pairs](#pairs) · [How it is set](#how-it-is-set) · [Letters you need](#letters-you-need) · [Your own font](#your-own-font)

The headline font is fixed, so it carries most of the voice. The text font should be quiet and may change later.

## Choose

Read the name of the channel aloud. How is it said: shouted, whispered, explained, sung? Then look at how its world makes letters. Set the real name and one real headline in three fonts before choosing (`assets/brand/fonts.png` shows all, `bk.py fonts` lists them).

| World | Bundled |
|---|---|
| signs, tickets, sport, transport | Big Shoulders, Archivo (also very wide or narrow with `font-stretch`) |
| old print, almanac, workshop | Bitter, Young Serif |
| letters, essays, slow stories | Newsreader, Instrument Serif |
| theatre, food, one big word | Gloock |
| code, instruments, receipts | Martian Mono |
| studio, art school, tech | Syne, Unbounded, Bricolage Grotesque |
| children, play, sweets | Fredoka, Baloo Chettan 2 |
| quiet text under any of these | Hanken Grotesk, Newsreader, Archivo |

Instrument Serif, Young Serif and Gloock have one weight only. Asking for bold makes the browser fake it.

## Pairs

Contrast, not similarity: a loud headline with a calm text font, or one family in two far-apart weights. Two characterful fonts fight.

## How it is set

Write this in `DESIGN.md`, because the same font set differently is a different voice: capitals or not, tight or wide (`letterSpacing: "-0.02em"`), stacked tightly or airy. Example: "always capitals, lines touching, never centred".

## Letters you need

The tool checks the name, the numbers and ₹. Test more: `bk.py fonts --text "Größe ₹ അറിവ്"`. When one sign is missing, another font steps in; for ₹ that is usually harmless, in a price as the main picture it is not.

**Malayalam and other scripts** go in `typography.native`:

```yaml
  native:
    fontFamily: "Anek Malayalam"
    fontWeight: 800
```

Bundled: Anek Malayalam (sturdy, many weights), Baloo Chettan 2 (soft headline), Manjari (light, for text). `--font-display` then falls through to it by itself. Give Malayalam more line height (1.3 or more) and never letter spacing. Compare its size with the Latin next to it by eye. For Tamil, Hindi and others put a font file in `brand/fonts`.

Ask a reader of the script to check new words. A font can draw a misspelling perfectly.

## Your own font

Put the `.ttf` (best, because the logo tool can read it) or `.woff2` in `brand/fonts` with its licence, and use its family name in `DESIGN.md`. Check that the licence allows web and video use; the tool cannot.
