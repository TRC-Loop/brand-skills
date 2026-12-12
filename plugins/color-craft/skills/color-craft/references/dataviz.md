# Color for charts

## Contents

1. Three kinds of palette
2. Categorical
3. Sequential
4. Diverging
5. Rules for all charts
6. Commands

## 1. Three kinds of palette

| Data | Palette | Encodes with |
|---|---|---|
| Categories with no order (products, countries) | categorical | hue, backed by lightness |
| Ordered values from low to high (counts, rates) | sequential | lightness |
| Values around a meaningful middle (change, deviation, sentiment) | diverging | two hues plus lightness |

Using the wrong kind misleads: a rainbow on ordered data invents boundaries that are not there, and a sequential ramp on categories implies an order.

## 2. Categorical

- **Fewer is better.** Up to about 6 colors is comfortable, 8 is the practical limit. Beyond that, group small categories into "other", use small multiples, or label lines directly.
- **Use a published set for 8 or fewer.** They were designed and tested for color-blind viewers:

| Set | Colors | Notes |
|---|---|---|
| Okabe-Ito | 8 | the standard recommendation; includes black |
| Tol bright | 7 | good on white |
| Tol vibrant | 7 | stronger, good for lines |
| Tol muted | 9 | softer, good for filled areas and maps |
| Tol high contrast | 3 | also works in grayscale |

- **Use them in the given order** and do not interpolate between them to get more.
- **Generated sets** (`--generate N`) alternate lightness so neighbors differ in more than hue, but they are not tested like the published ones. Always run `cvd.py`.
- **Assign color by meaning and keep it stable.** The same category has the same color in every chart. Do not let a library reassign colors when a series is filtered out.
- **Emphasis:** make one series colored and the rest gray. It reads faster than eight colors.
- **Area matters:** large filled areas need lower chroma; thin lines and small dots need higher chroma and enough contrast with the background (3:1).

## 3. Sequential

- **Lightness must change steadily in one direction.** That is what the eye reads as "more".
- **Light means low on a light background,** dark means high. On a dark background, reverse it: the extreme value should contrast most with the background.
- **Single hue** is the safest. **Multi-hue** ramps (like viridis: purple, blue, green, yellow) give more distinguishable steps while keeping lightness monotonic, and survive grayscale and color blindness.
- **Never use a rainbow** for ordered data. Its lightness goes up and down, it creates false edges, and it fails for color-blind readers.
- **Classes:** 5 to 7 steps for choropleths and heatmaps with a legend. More steps than that cannot be matched to a legend by eye.
- A slight hue shift across a single-hue ramp (`--hue-shift 30` to `60`) makes steps easier to tell apart.

## 4. Diverging

- **Two hues with a neutral light middle.** Both arms must have matching lightness at matching distances, or one side looks more important.
- **The middle goes on a meaningful value:** zero, a target, the average. If there is no such value, the data is sequential.
- **Safe hue pairs:** blue and orange, blue and red, purple and green. Avoid red and green.
- **Use an odd number of steps** when the middle value itself occurs in the data, an even number when it does not.
- On a dark background, make the middle dark and the ends light.

## 5. Rules for all charts

- **Do not rely on color alone.** Label lines directly, vary markers and dashes, use patterns for fills, order the legend like the data.
- **Gray is a color.** Use it for context, gridlines, and everything that is not the point.
- **Keep chart colors separate from ui status colors,** or a red series will look like an error. If a series really means good or bad, then use them on purpose.
- **Contrast:** lines and markers 3:1 against the background; text labels 4.5:1. A light yellow series on white fails; give it a darker outline or pick another color.
- **Missing data** gets a neutral gray or a hatch pattern that is not on the scale.
- **Dark mode needs its own check.** Categorical colors usually need to be lighter and a little less saturated; sequential ramps should be reversed.
- **Legends:** same order as the chart, swatches large enough to compare.

## 6. Commands

```bash
python3 scripts/dataviz.py categorical --set okabe-ito --n 5
python3 scripts/dataviz.py categorical --set tol-muted
python3 scripts/dataviz.py categorical --generate 6 --seed "#3b82f6"
python3 scripts/dataviz.py sequential --hue 250 --n 7 --hue-shift 40
python3 scripts/dataviz.py sequential --preset viridis --n 7
python3 scripts/dataviz.py diverging --low 250 --high 30 --n 9

# then check and look
python3 scripts/dataviz.py categorical --n 6 --format json -o chart.json
python3 scripts/cvd.py chart.json
python3 scripts/preview.py chart.json --cvd -o chart.png
```

The scripts warn when a ramp's lightness is not monotonic or when steps are too close to tell apart.
