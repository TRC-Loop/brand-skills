# Color that looks generated

Some color choices show up on so many generated and templated pages that people now read them as "nobody chose this". None is wrong in itself. Each is fine when the brand calls for it or the user asks. The problem is reaching for them by reflex, because then the page looks like every other page.

`audit.py` looks for the five habits below and lists them under "generated look". Treat each finding as a question ("was this chosen?"), not as an error.

## 1. The stock purple-blue gradient

Indigo to violet, blue to purple, purple to pink, cyan to violet. See `gradients.md` section 9 for the values, how the check works and what to use instead.

## 2. Tailwind's default accent as the brand

Tailwind ships a palette, and its `indigo-500` / `indigo-600` (`#6366f1`, `#4f46e5`) and `violet-500` / `violet-600` became the default "brand" of countless starter templates, usually on `slate` grays (`#0f172a` text, `#f8fafc` background, `#64748b` muted). Used as they come, they say "the project kept the defaults".

The audit reports this when indigo or violet 500 to 700 appears at least 3 times, as classes (`bg-indigo-600`) or as values. It catches the v3 hex values and the v4 oklch values. When slate appears 3 or more times as well, it says so.

Instead:

- **Derive the accent from the brand color**, then generate a full scale from it: `scale.py "#BRAND" --style tailwind --name brand`. Components use `brand-600`, not `indigo-600`.
- **Tint the neutrals toward the brand hue**, not toward slate's blue: `theme.py "#BRAND"` does this. A warm brand on cool slate grays looks pasted on.
- When the brand really is indigo, keep it but shift it a few degrees and change its lightness so it is the brand's own indigo, not the template's.

## 3. Neon glow on near black

Vivid colored `box-shadow`, `text-shadow` or `drop-shadow()` glows (cyan, violet, pink, green) on a black or near-black page. It is the "futuristic" look of generated landing pages and dashboards. It also costs legibility: a glow behind text blurs its edges and lowers the contrast at the very place the eye reads.

The audit reports a glow when all of these hold:

- the shadow color is vivid (OKLCH chroma 0.12 or more), light (lightness 0.55 or more) and at least 30% opaque
- the blur is 12 px or more
- the shadow is centered: neither offset is more than a quarter of the blur, so it lights up around the element instead of casting a shadow
- the page background is near black: a dark `html`, `body`, `:root`, `main` or `--bg` value, or `bg-black` / `bg-*-950` on one of those elements

So a soft tinted drop shadow (`0 6px 12px` at 20%), a focus ring (`0 0 0 3px`) and an elevation shadow (`0 12px 32px`) do not count.

Instead:

- **Show elevation with lighter surfaces** in dark mode (`ui-color.md`), not with light leaking out of the card.
- **Keep at most one glow** for the single most important element (a live indicator, the main call to action), and keep it subtle: low opacity, close to the brand hue.
- **Never glow behind body text.**

## 4. Glassmorphism

A translucent white panel with `backdrop-filter: blur()` (in Tailwind `backdrop-blur bg-white/10`), usually over a gradient or blob background. It is the default "premium" card of generated pages.

Besides looking stock, it makes contrast unknowable: the text sits on whatever happens to be behind the panel, so no checker can tell whether it passes, and it changes as the page scrolls.

The audit reports a backdrop blur together with a translucent light background in the same rule or class list: white or near white (lightness 0.85 or more) at 50% opacity or less. A dark scrim with a blur, such as a modal backdrop or a tag over a photo, does not count, and neither does a translucent border.

Instead:

- **Use a solid surface** one step lighter (dark mode) or darker (light mode) than the background, from the theme's surface tokens.
- If the design needs translucency, **check contrast against the worst background** the panel can sit on, and raise the panel's opacity until the worst case passes.

## 5. Rainbow badges

Tags, categories and labels each in their own soft color: `bg-green-100 text-green-800`, `bg-blue-100 text-blue-800`, `bg-yellow-100 ...`, `bg-purple-100 ...`, `bg-pink-100 ...`. It looks lively in a screenshot and means nothing: the reader cannot learn what blue means, and the real status colors (success, warning, danger) drown among the decoration.

The audit reports soft badge pairs (a 50 to 200 background with a 600 to 900 text of the same family) in 5 or more color families. Gray families (slate, gray, zinc, neutral, stone) are not counted, so a set of success, warning and danger badges plus a neutral one passes.

Instead:

- **One neutral badge style** for categories and tags. Let the text do the work.
- **Color only for status**, from the theme's semantic colors, and the same color every time for the same meaning.
- If categories truly need colors (a calendar, a chart legend), **take them from a tested categorical set** (`dataviz.py categorical --set okabe-ito`) and show the same mapping in a legend.

## Not checked by the scripts

Look for these yourself:

- **Gradient text** on headlines, in any colors (`pitfalls.md`).
- **Blurred color blobs** behind the hero (two or three large radial gradients in brand colors, heavily blurred).
- **Pure black** (`#000`) backgrounds with fully saturated accents: harsh, and it smears on OLED screens when scrolling. Use a tinted near-black such as the dark `background` from `theme.py`.
- **Every element a different accent.** Buttons, links, icons and headings each in another hue. One accent is enough (`SKILL.md`).
- **Default status colors** that do not fit the brand: raw `#22c55e` green and `#ef4444` red on a muted, warm palette. Generate status colors with `theme.py`, which fits them to the brand's lightness and chroma.
