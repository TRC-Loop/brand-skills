# Modern CSS color

Browser support moves. Everything here works in current evergreen browsers as of the time of writing, but check support for the project's targets before relying on the newer items, and keep fallbacks where noted.

## Contents

1. Notations
2. Fallbacks
3. Deriving colors in CSS
4. Light and dark
5. Wide gamut
6. Gradients
7. Tokens in other formats

## 1. Notations

```css
color: #3b82f6;                      /* hex, sRGB */
color: rgb(59 130 246 / 0.5);        /* space-separated, slash for alpha */
color: hsl(217 91% 60%);
color: oklch(62.3% 0.188 259.8);     /* lightness, chroma, hue */
color: oklab(62.3% -0.03 -0.19);
color: color(display-p3 0.30 0.50 0.93);
```

- Prefer the space-separated form. Comma forms (`rgba(0, 0, 0, 0.5)`) still work but cannot be mixed with the new syntax.
- `oklch()` lightness accepts a percent or 0 to 1; chroma is a plain number (0.4 is 100%); hue is degrees.
- An out-of-gamut `oklch()` is mapped by the browser, and browsers do not all map alike. Emit colors that are already in gamut (the scripts do).

## 2. Fallbacks

A normal property falls back by cascade:

```css
color: #3b82f6;
color: oklch(62.3% 0.188 259.8);   /* ignored where unsupported */
```

A custom property does not. It accepts any value, so the second line always wins and breaks older browsers. Use `@supports`:

```css
:root { --primary: #3b82f6; }
@supports (color: oklch(0 0 0)) {
  :root { --primary: oklch(62.3% 0.188 259.8); }
}
```

`--format css --notation oklch --fallback` writes exactly this.

## 3. Deriving colors in CSS

**color-mix()** blends two colors. Always name the space.

```css
--primary-hover: color-mix(in oklab, var(--primary) 88%, black);
--primary-subtle: color-mix(in oklab, var(--primary) 12%, var(--background));
--overlay: color-mix(in srgb, var(--text) 50%, transparent);
```

Mixing with black or white in OKLab is a quick way to get states, but it lowers chroma as well as lightness. For a scale, generate real steps.

**Relative color syntax** changes channels of an existing color:

```css
--primary-hover: oklch(from var(--primary) calc(l - 0.05) c h);
--primary-muted: oklch(from var(--primary) l calc(c * 0.5) h);
--primary-a20:   oklch(from var(--primary) l c h / 0.2);
--complement:    oklch(from var(--primary) l c calc(h + 180));
```

Results can leave the gamut (for example when raising lightness at high chroma). Keep adjustments small or precompute.

**currentColor** makes icons and borders follow text color.

**contrast-color()** (picks black or white for a background) is in the specification but not something to rely on yet. Compute the on-color ahead of time.

## 4. Light and dark

Three ways to switch, all supported by `--dark`:

```css
/* attribute, set by a toggle */
:root { --background: #fafafa; }
[data-theme="dark"] { --background: #0f1115; }

/* system preference */
@media (prefers-color-scheme: dark) { :root { --background: #0f1115; } }

/* light-dark(), one declaration per token */
:root { color-scheme: light dark; --background: light-dark(#fafafa, #0f1115); }
```

- Set `color-scheme` so form controls, scrollbars and the canvas match.
- To support both a toggle and the system preference, define the dark values once and apply them under both selectors, or drive `color-scheme` from the toggle and use `light-dark()`.
- Add `<meta name="color-scheme" content="light dark">` to avoid a white flash before CSS loads.
- `prefers-contrast: more` and `forced-colors: active` are worth a look for high-contrast users.

## 5. Wide gamut

Display P3 screens (most phones, recent laptops) show more vivid colors than sRGB, mainly greens, reds and oranges.

```css
:root { --accent: #00c758; }
@media (color-gamut: p3) {
  :root { --accent: oklch(72% 0.26 150); }
}
```

- Use it for accents only, always with an sRGB value first.
- `convert.py` reports whether a color is inside sRGB, inside P3, or outside both, and prints `color(display-p3 ...)`.
- Images and canvas need their own P3 handling; this covers CSS colors only.

### Generating P3 values

Every generator takes `--p3` (written for `css`, `tailwind` and `json`):

```bash
python3 scripts/theme.py "#22c55e" --format css --p3
python3 scripts/scale.py "#e11d48" --style tailwind --name brand --format tailwind --p3
```

The sRGB tokens stay as they are. After them comes one `@media (color-gamut: p3)` block that gives the vivid tokens a `color(display-p3 ...)` value. How a token is widened:

- **Only clearly colored tokens.** A token must use at least half the chroma sRGB allows at its lightness and hue. Neutrals, surfaces and text stay sRGB. Tokens where P3 would not look different (OKLab distance under 0.01) are left out.
- **Same share of the wider gamut.** A token at 90% of the sRGB limit goes to 90% of the P3 limit, so a primary and its hover and active states keep their relation to each other.
- **Same hue, same luminance.** Lightness is solved again so the relative luminance does not change. Every WCAG and APCA result of the sRGB value therefore holds for the P3 value; no separate contrast check is needed.
- **Dark mode stays right.** The light `:root` block inside the query comes after the sRGB dark block and has the same specificity, so it would win in dark mode too. The script repeats those tokens in the query's dark block, so dark mode keeps its own values.

In JSON, widened tokens get a `"p3"` field next to `"hex"` and `"oklch"`. Other formats get sRGB only, and the script says so.

## 6. Gradients

```css
background: linear-gradient(90deg in oklab, #f97316, #e11d48);
background: linear-gradient(90deg in oklch, #f97316, #e11d48);
background: linear-gradient(90deg in oklch longer hue, #f97316, #e11d48);
background: conic-gradient(from 0deg in oklch longer hue, red, red);
```

Name the interpolation space explicitly; do not depend on the default. For older browsers and for SVG, put a baked-stop version first (see `gradients.md`).

## 7. Tokens in other formats

| Format | Flag | Notes |
|---|---|---|
| CSS custom properties | `--format css` | `--dark attr|class|media`, `--fallback` |
| Tailwind v4 | `--format tailwind` | scales go into `@theme`; themed tokens become CSS variables mapped with `@theme inline` |
| Design tokens JSON | `--format dtcg` | Design Tokens Format Module 2025.10: `$type: color`, `$value` with `colorSpace`, `components`, optional `alpha`, `hex` |
| SCSS | `--format scss` | dark tokens get a `-dark` suffix |
| TypeScript | `--format ts` | `as const` object |
| Kotlin (Compose) | `--format kotlin` | `Color(0xAARRGGBB)` |
| Go | `--format go` | hex string constants |
| Palette JSON | `--format json` | input for `preview.py`, `cvd.py` |

Tailwind v3 and earlier configure colors in `tailwind.config.js`; use `--format ts` or `json` and paste the object there. Native platforms take sRGB: use hex notation.
