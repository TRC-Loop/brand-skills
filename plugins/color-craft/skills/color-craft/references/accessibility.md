# Accessibility: contrast and color vision

## Contents

1. WCAG 2 requirements
2. What WCAG 2 gets wrong, and APCA
3. Running the checks
4. Skipping the checks
5. Color blindness
6. Other conditions

## 1. WCAG 2 requirements

WCAG 2.x is the legal baseline in most places (it underlies EN 301 549 in the EU, and ADA and Section 508 practice in the US). Level AA is the usual target.

| Criterion | Level | Requirement |
|---|---|---|
| 1.4.3 Contrast (minimum) | AA | text 4.5:1; large text 3:1 |
| 1.4.6 Contrast (enhanced) | AAA | text 7:1; large text 4.5:1 |
| 1.4.11 Non-text contrast | AA | 3:1 for the parts of controls and graphics needed to understand them: input borders, icons, focus indicators, chart lines |
| 1.4.1 Use of color | A | color is never the only way information is conveyed |

Details that are easy to get wrong:

- **Large text** means at least 24px, or at least 18.66px and bold (18pt and 14pt).
- **No rounding.** 4.499:1 fails 4.5:1.
- **Exempt:** disabled controls, purely decorative elements, logos and brand names, text that is part of a photo.
- **Transparency counts as displayed.** Check the color after it is blended onto its background. `contrast.py` composites alpha for you.
- **Text over images or gradients:** check against the worst spot, or put a scrim behind the text.
- **Hover, focus, visited, placeholder** all count as text.
- A filled button whose label identifies it does not need 3:1 between its fill and the page. An input with no label inside it does need a 3:1 border.
- Links inside body text that are not underlined need 3:1 against the surrounding text as well as 4.5:1 against the background. Underlining is simpler.

## 2. What WCAG 2 gets wrong, and APCA

The WCAG 2 ratio is a simple luminance formula. Two known weaknesses:

- **It overrates dark pairs.** Mid-gray text on near-black can pass 4.5:1 and still be hard to read. Dark themes are where this bites.
- **It underrates some light-on-color pairs.** White on orange or mid-blue often reads better than black on the same color, though the ratio says the opposite.

APCA (the method drafted for WCAG 3) models perception better. It gives an Lc value from about -108 to 106; the sign only says which side is lighter. It is polarity-aware and depends on font size and weight.

| Lc | Use |
|---|---|
| 90 | preferred for body text |
| 75 | minimum for body text |
| 60 | content text at about 16px bold or 24px regular and up; roughly where 4.5:1 sits for light backgrounds |
| 45 | large headings, ui labels; roughly 3:1 |
| 30 | minimum for placeholder, disabled and other non-essential text |
| 15 | lower limit of visibility for non-text |

APCA is not yet a standard, and WCAG 3 is still a draft. So in this skill **WCAG 2 decides pass or fail, and APCA is reported as advice.** When they disagree:

- Passes WCAG 2, weak in APCA (typical in dark mode): raise the contrast anyway.
- Fails WCAG 2, strong in APCA (white on a mid-tone brand color): it fails the legal baseline. Say so, and let the user decide knowingly.

## 3. Running the checks

```bash
python3 scripts/contrast.py "#6b7280" "#ffffff"                 # one pair, body text, AA
python3 scripts/contrast.py "#6b7280" "#ffffff" --level aaa --fix
python3 scripts/contrast.py "#94a3b8" "#ffffff" --kind ui       # 3:1 for borders and icons
python3 scripts/contrast.py --pairs pairs.txt                   # "fg bg [text|large|ui] [label]" per line
python3 scripts/contrast.py --matrix "#111" "#3b82f6" "#fff"    # everything on everything
```

Exit code 1 means at least one pair failed. `--fix` proposes the nearest lightness of the same hue that passes. `theme.py` runs these checks itself for every pair its tokens promise.

What to check in a real design: body text on every surface, muted text on every surface, text on every filled color, link color on the page, input borders and focus ring, each status text on its tinted background, chart lines on the chart background.

## 4. Skipping the checks

The user may ask to skip accessibility checks (art, a moodboard, a logo exploration, a one-off graphic). That is their call.

- Ask once at the start whether to check: AA, AAA, or skip.
- If skipped: pass `--skip-checks` to `theme.py`, do not run `contrast.py` or `cvd.py`.
- Do not describe the result as accessible or compliant.
- State in one line at delivery that contrast was not checked, so nobody ships it by mistake.
- If something is obviously unreadable, mention it once without rerunning the argument.

## 5. Color blindness

About 8% of men and 0.5% of women have a color vision deficiency.

| Type | Affects | Confuses |
|---|---|---|
| Deuteranomaly, deuteranopia | green cones; the most common | red, green, orange and brown; purple and blue |
| Protanomaly, protanopia | red cones; reds also look darker | the same pairs, plus red against black or dark gray |
| Tritanomaly, tritanopia | blue cones; rare | blue and green; yellow and pink |
| Achromatopsia | no color at all; very rare | everything but lightness |

Rules:

- **Lightness difference survives every type.** Colors that differ clearly in lightness stay distinguishable.
- **Blue against orange or yellow is the safe hue pair** for red-green deficiencies.
- **Red against green of similar lightness is the classic failure.** Fix with lightness, then an icon.
- **Pure red on black** nearly disappears for protan viewers.
- **Never encode meaning in hue alone:** status needs an icon or label, charts need direct labels, patterns or different markers, links need an underline or weight.

```bash
python3 scripts/cvd.py "#16a34a" "#dc2626" "#2563eb"
python3 scripts/preview.py palette.json --cvd -o sheet.png
```

`cvd.py` simulates full dichromacy (the worst case; most affected people have the milder anomalous forms) with the Machado 2009 matrices and measures OKLab distance between every pair. Under 0.06 counts as confusable, under 0.10 as close. These thresholds are a working heuristic, not a standard. Grayscale is reported too but does not fail the check.

## 6. Other conditions

- **Low vision:** benefits from high contrast and from not using thin, light type.
- **Astigmatism, dyslexia, light sensitivity:** maximum contrast (white on black) can make text glow or swim. Off-white on dark gray is easier.
- **Bright sunlight, cheap or dim screens, night mode filters:** all reduce contrast. A palette that only just passes has no margin.
- **Forced colors / high contrast mode:** the system replaces your colors. Do not convey state only through background color; keep borders and use system color keywords where needed.
- **prefers-contrast: more:** consider a variant with stronger borders and text.
