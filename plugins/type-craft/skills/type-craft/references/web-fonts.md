# Web fonts: hosting, loading, fallbacks

## Contents

1. Self-host by default
2. Google Fonts and the GDPR
3. Formats
4. The @font-face rule
5. Loading behavior
6. Fallback fonts that do not shift the layout
7. Subsetting
8. Variable fonts
9. Budget and checklist

## 1. Self-host by default

Serve the font files from your own domain.

- **Privacy:** no visitor data goes to a third party.
- **Speed:** no extra DNS lookup and connection. Browsers no longer share caches between sites, so a shared CDN has no caching advantage.
- **Control:** you choose the subset, the features kept and the cache lifetime, and nothing changes under you.

How:

1. Get the files: from the foundry, from the project's releases, from Google Fonts (download button), or from a packager such as Fontsource (`npm install @fontsource-variable/<name>`), which ships WOFF2 files and CSS.
2. Convert to WOFF2 and subset if needed (section 7).
3. Write the CSS: `python3 scripts/fontface.py fonts/ --url /fonts/`.
4. Serve with a long cache lifetime and a file name that changes when the font does: `Cache-Control: public, max-age=31536000, immutable`.
5. Fonts loaded from another origin need CORS headers. Same origin avoids that.

## 2. Google Fonts and the GDPR

**Say this whenever a Google Fonts CDN link appears in something you write or review.**

Loading a font with `<link href="https://fonts.googleapis.com/...">` or `@import` makes every visitor's browser connect to Google's servers, which transmits the visitor's IP address to Google.

- A German court ruled this unlawful without consent: Landgericht München I, judgment of 20 January 2022, case 3 O 17493/20. It treated the dynamic IP address as personal data, rejected "legitimate interest" as a basis because the fonts could have been self-hosted, and awarded the visitor 100 euros in damages plus an injunction.
- The ruling was followed by mass warning letters to site operators in Germany and Austria demanding roughly 100 to 200 euros each. Many of those were later challenged as abusive, but the underlying point stands.
- It is a regional court decision, not a ban on Google Fonts. The fonts themselves are open source and may be self-hosted. The problem is only the request to Google.
- The same reasoning applies to any third-party font host: Adobe Fonts (which cannot be self-hosted at all under its terms), other CDNs.

What to do:

| Option | Effect |
|---|---|
| Self-host the files | no third-party request. The clean solution |
| A privacy-focused CDN in the EU, such as Bunny Fonts (a drop-in replacement for the Google Fonts URL scheme that states it does not log) | removes the transfer to Google; still a third-party request to disclose |
| Load from Google only after consent | legally possible, but a consent banner for a font is poor design |

`lint.py` flags `fonts.googleapis.com`, `fonts.gstatic.com` and `use.typekit.net` in CSS and HTML. This is general information, not legal advice; for a concrete case ask a lawyer or data protection officer.

## 3. Formats

| Format | Status |
|---|---|
| WOFF2 | the only format you need. Brotli-compressed, supported by every current browser |
| WOFF | older fallback; needed only for very old browsers |
| TTF, OTF | desktop formats. Work in `@font-face` but are much larger. Convert |
| EOT, SVG fonts | obsolete. Remove |

Convert with fontTools:

```bash
pip install fonttools brotli
pyftsubset Font.ttf --flavor=woff2 --layout-features='*' --name-IDs='*' --unicodes='*' --output-file=Font.woff2
```

`--unicodes='*'` keeps every character (conversion only). `--layout-features='*'` keeps kerning, ligatures and all other features; without it pyftsubset drops everything except a default set. `--name-IDs='*'` keeps the license and designer entries in the file; without it pyftsubset removes them, and `fontinfo.py` then reports no license.

## 4. The @font-face rule

```css
@font-face {
  font-family: "Hanken Grotesk";
  src: url("/fonts/HankenGrotesk.woff2") format("woff2");
  font-weight: 100 900;        /* a range for a variable font; a single number for a static file */
  font-style: normal;
  font-display: swap;
}

@font-face {
  font-family: "Hanken Grotesk";
  src: url("/fonts/HankenGrotesk-Italic.woff2") format("woff2");
  font-weight: 100 900;
  font-style: italic;
  font-display: swap;
}
```

- One rule per file. Same `font-family` name for all weights and styles of a family; the browser picks by `font-weight` and `font-style`.
- Declare the real weight. A bold file declared as 400 gets synthetic bold on top when used in `<strong>`.
- If a weight or style is missing, the browser fakes it by smearing or slanting. Load the real file or add `font-synthesis: none` so it fails visibly.
- `fontface.py` reads family, weight and style from the files, so the CSS cannot disagree with them.

```bash
python3 scripts/fontface.py fonts/ --url /fonts/ --display swap
python3 scripts/fontface.py fonts/ --url /fonts/ --latin     # adds a latin unicode-range to each rule
```

## 5. Loading behavior

While a web font loads, the browser either hides the text (FOIT, flash of invisible text) or shows a fallback and swaps (FOUT, flash of unstyled text).

| `font-display` | Behavior | Use |
|---|---|---|
| `swap` | fallback immediately, swap whenever the font arrives | body text; the usual choice. Pair with a matched fallback (section 6) |
| `fallback` | very short invisible period, swap only if the font arrives within about 3 seconds | body text where a late swap would annoy |
| `optional` | very short invisible period; uses the font only if it is already there, otherwise keeps the fallback for this page view | fastest and no layout shift; the font may not show on the first visit |
| `block` | invisible for up to about 3 seconds | icon fonts only |
| `auto` | browser decides, usually like block | avoid |

Preload the one or two files needed for the first screen:

```html
<link rel="preload" href="/fonts/HankenGrotesk.woff2" as="font" type="font/woff2" crossorigin>
```

- `crossorigin` is required even for same-origin fonts, or the file is fetched twice.
- Preload only what is used above the fold. Preloading every weight slows the page.
- Put `@font-face` rules in the main stylesheet or inline in the head, not behind `@import`.
- `unicode-range` on a rule tells the browser to download that file only if the page uses characters in the range. It does not shrink the file.

## 6. Fallback fonts that do not shift the layout

When the web font replaces the fallback, text reflows if the two have different widths or line metrics. Lines break elsewhere, buttons change size, content jumps (cumulative layout shift).

Fix: define a second font face that points at a local font and reshape it to match the web font.

```css
@font-face {
  font-family: "Hanken Grotesk Fallback";
  src: local("Arial");
  size-adjust: 101.2%;         /* scales glyphs so average width matches */
  ascent-override: 98.8%;      /* line box metrics of the web font, divided by size-adjust */
  descent-override: 26.1%;
  line-gap-override: 0%;
}
body { font-family: "Hanken Grotesk", "Hanken Grotesk Fallback", sans-serif; }
```

The arithmetic:

```
size-adjust        = average width of web font (em) / average width of fallback (em)
ascent-override    = web ascent  / (web units per em × size-adjust)
descent-override   = web descent / (web units per em × size-adjust)
line-gap-override  = web line gap / (web units per em × size-adjust)
```

```bash
python3 scripts/fallback.py fonts/HankenGrotesk.woff2
python3 scripts/fallback.py fonts/Serif.woff2 --fallback times
python3 scripts/fallback.py fonts/Web.woff2 --fallback /path/to/LocalFont.ttf
```

- The script measures average width weighted by how often each letter occurs in text, and uses the line metrics browsers use (typo metrics if the font sets that flag, hhea otherwise).
- Built-in fallbacks: Arial, Times New Roman, Courier New. They exist on Windows and macOS. Android and most Linux systems do not have them and fall through to the generic family; add another fallback face for Roboto with `--fallback` and the Roboto file if Android matters.
- The match is for width on average. Individual lines can still differ by a character or two.
- The values print as percentages. `fontTools` is required.
- With a matched fallback, `font-display: swap` is nearly invisible.

## 7. Subsetting

A font with 3000 glyphs for 100 languages can be 300 to 600 kB. A Latin subset is often 15 to 40 kB.

```bash
# latin and common punctuation, all features kept
pyftsubset Font.ttf --flavor=woff2 --layout-features='*' --name-IDs='*' \
  --unicodes="U+0000-00FF,U+0131,U+0152-0153,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2212" \
  --output-file=Font-latin.woff2
```

- **Keep the characters your languages need.** U+0000-00FF covers German (ä ö ü ß) and Western European. Add U+1E9E for capital ẞ, U+0100-017F for Central European, and the typographic punctuation range U+2000-206F for quotes and dashes.
- **Keep features.** `--layout-features='*'`, or list the ones you use. A subset without `kern` loses its kerning.
- **Check the license.** Some licenses forbid modifying or subsetting; the OFL allows it (see `licenses.md`).
- **Test user-generated content.** A name with a character outside the subset renders in the fallback font, mid-word.
- Several subsets with `unicode-range` let browsers download only what a page needs; `fontface.py --latin` adds the Latin range.
- Run `fontinfo.py` on the result to confirm coverage and features survived.

## 8. Variable fonts

One file contains a whole range of weights (and sometimes width, slant, optical size).

- **Worth it when you use three or more weights** of a family; the file is larger than one static weight and smaller than several.
- **Declare the range** in `@font-face`: `font-weight: 100 900`, `font-stretch: 75% 125%`.
- Use standard properties for standard axes (`font-weight`, `font-stretch`, `font-style`, `font-optical-sizing`), and `font-variation-settings` only for custom axes.
- Roman and italic are usually two files.
- You can cut what you do not use: `fonttools varLib.instancer Font.ttf opsz=14 wght=400:700 -o Font-cut.ttf` pins the optical size and limits the weight range. Compare the WOFF2 sizes afterwards. The saving depends on how the font is built: pinning a whole axis usually helps a lot, narrowing a range sometimes saves nothing.
- `features.py` lists a font's axes and ranges.

## 9. Budget and checklist

A reasonable budget: at most two families, three or four files, under about 100 to 150 kB of fonts for the first view.

- [ ] Files self-hosted, WOFF2 only
- [ ] No request to fonts.googleapis.com, fonts.gstatic.com or use.typekit.net
- [ ] `font-display` set on every `@font-face`
- [ ] Real files for every weight and style in use; nothing synthesized
- [ ] Preload for the body font only, with `crossorigin`
- [ ] Matched fallback face (`fallback.py`), and a generic family at the end of every stack
- [ ] Subset covers the languages; kerning and needed features kept
- [ ] Long cache lifetime, versioned file names
- [ ] License allows web use and self-hosting
- [ ] `lint.py` clean
