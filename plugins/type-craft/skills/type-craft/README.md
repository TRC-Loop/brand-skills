# type-craft

A Claude skill for typography: choosing and pairing fonts, calculating sizes, spacing and kerning, OpenType features, web font loading, licenses, accessible text, and designing a custom font. It measures with scripts instead of guessing, and steers away from the fonts and habits that make a page look generated.

## What it does

- **Picks fonts on purpose.** A catalog of 88 open-source fonts with tone and use tags, and alternatives for the defaults every generated page uses (Inter, Instrument Sans, Instrument Serif, Space Grotesk, Geist and others).
- **Reads font files.** x-height, proportions, vertical metrics, features, ligatures, coverage, kerning, embedded license.
- **Calculates sizes.** Modular scales, golden ratio, fluid `clamp()` values, line height, line length, x-height matching, size from viewing distance.
- **Shows which letter pairs fall apart without kerning,** and suggests values for a font you are building.
- **Switches on OpenType features** with the right CSS, including the designer's names for stylistic sets.
- **Writes `@font-face` rules and metric-matched fallbacks** for self-hosted fonts.
- **Lints CSS and HTML** for zoom blockers, unreadable text, loading problems, third-party font CDNs and template habits such as tiny all-caps labels and hairline weights.
- **Builds a font** from SVG glyph drawings and checks it.

## Install

Copy the `type-craft` folder into your skills directory, or add it to a plugin as `skills/type-craft/`.

## Requirements

- Python 3.8 or newer.
- `scale.py`, `lint.py`, `fontpick.py`, `sizes.awk` and `typecalc.py` (without `--font`) need nothing else.
- The font scripts need fontTools: `pip install fonttools`
- Reading or writing WOFF2 needs brotli: `pip install brotli`
- PNG output needs `rsvg-convert` (librsvg) or `pip install cairosvg`. Without either, the scripts write SVG and say so.

## Scripts

Run from the skill folder, or give the full path to the script.

```bash
# choose
python3 scripts/fontpick.py --class sans --use ui --tone neutral --n 5
python3 scripts/fontpick.py --instead "Inter"
python3 scripts/fontpick.py --pair "Hanken Grotesk"
python3 scripts/fontpick.py --overused
python3 scripts/fontpick.py --list

# read a font
python3 scripts/fontinfo.py Font.woff2
python3 scripts/fontinfo.py Font.woff2 --json
python3 scripts/features.py Font.woff2
python3 scripts/features.py Font.woff2 --css
python3 scripts/specimen.py Font.woff2 -o specimen.png
python3 scripts/specimen.py Font.woff2 -o specimen.png --dark --text "Hamburgefonstiv"

# calculate
python3 scripts/scale.py --base 16 --ratio 1.25 --down 2 --up 6
python3 scripts/scale.py --base 16 --ratio major-third --format css -o type.css
python3 scripts/scale.py --fluid 360:1280 --max-base 18 --max-ratio perfect-fourth --format tailwind
python3 scripts/typecalc.py convert 18px
python3 scripts/typecalc.py ratio 16 --ratio golden --steps 5
python3 scripts/typecalc.py measure --size 17 --chars 66 --font Font.woff2
python3 scripts/typecalc.py leading --size 17 --width 600
python3 scripts/typecalc.py match FontA.woff2 FontB.woff2 --size 16
python3 scripts/typecalc.py distance --meters 3 --font Font.woff2

# kerning
python3 scripts/kerncheck.py Font.woff2
python3 scripts/kerncheck.py Font.woff2 --text "AVATAR Type, Yo."
python3 scripts/kerncheck.py Font.woff2 --preview pairs.png

# load
python3 scripts/fontface.py fonts/ --url /fonts/ --display swap
python3 scripts/fontface.py fonts/ --url /fonts/ --latin
python3 scripts/fallback.py fonts/Font.woff2
python3 scripts/fallback.py fonts/Font.woff2 --fallback times --name "Font Fallback"

# check
python3 scripts/lint.py src/
python3 scripts/lint.py src/app.css index.html --strict
python3 scripts/lint.py src/ --json
awk -f scripts/sizes.awk src/app.css

# build a font
python3 scripts/buildfont.py glyphs/ -o out/MyFont.ttf
python3 scripts/fontcheck.py out/MyFont.ttf
python3 scripts/kerncheck.py out/MyFont.ttf --suggest -o kern.json --preview pairs.png
python3 scripts/buildfont.py glyphs/ -o out/MyFont.ttf --kerning kern.json
```

Scale formats: `table`, `css`, `scss`, `json`, `tailwind` (v4 `@theme`), `ts`.

`lint.py` and `fontface.py` take folders and walk them, skipping `node_modules`, `dist`, `build`, `vendor`, `out`, `target` and dot folders. `lint.py` reads `.css`, `.scss`, `.less` and the `<style>` blocks and viewport tag of `.html`, `.htm`, `.svelte`, `.vue` and `.astro` files.

Exit codes: `lint.py` and `fontcheck.py` exit 1 when they find errors (with `--strict`, also on warnings), 0 otherwise. Every script exits 2 on bad input with a one-line message.

## Limits

- The kerning check is a geometric model. On fonts that have kerning it lists observations, not defects.
- `lint.py` reads CSS as text. It does not resolve the cascade, custom properties, CSS-in-JS or utility classes in markup.
- `fallback.py` has built-in metrics for Arial, Times New Roman and Courier New only. Pass a font file for any other fallback.
- `buildfont.py` makes simple fonts: TrueType outlines, no hinting, pair kerning and ligatures, one master.
- The font catalog is a fixed list. Check availability and license at the source before shipping.
- The notes on GDPR and licenses are general information, not legal advice.

## Model note

Font choice and review work with any current model. Drawing glyphs for a custom font is hard: use Opus at medium effort or higher, or Fable 5.2. Smaller models produce more outline defects.

## License

MIT
