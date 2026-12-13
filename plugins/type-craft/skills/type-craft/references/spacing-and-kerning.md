# Spacing and kerning

Type is black shapes and the white between them. Good spacing makes the white even, so words hold together and no letter stands apart.

## Contents

1. Four kinds of space
2. Kerning: what it is
3. The pairs that fall apart
4. Checking a font's kerning
5. Kerning in CSS
6. Kerning headlines and logos by hand
7. Tracking (letter-spacing)
8. Word spacing
9. Common mistakes

## 1. Four kinds of space

| Space | Set by | Controls |
|---|---|---|
| Side bearings | the type designer, per glyph | the normal distance between any two letters |
| Kerning | the type designer, per pair | corrections for pairs whose shapes leave a hole or collide |
| Tracking | you, with `letter-spacing` | the overall looseness of a run of text |
| Word space, line space | the font and you | `word-spacing`, `line-height` |

Order matters when designing or fixing: side bearings first, kerning last. Kerning cannot repair bad basic spacing; it only handles the exceptions.

## 2. Kerning: what it is

Each glyph sits in a box. Letters are spaced by putting boxes side by side. That works for letters with straight sides (H, n, l). It fails when two shapes leave a wedge of white between them: the diagonal of A next to the diagonal of V, the overhanging arm of T above a lowercase o.

Kerning is a table of adjustments for specific pairs: "when A is followed by V, move V left by 70 units". A professional text font has hundreds to thousands of pairs, usually grouped into classes (all of A, À, Á, Â behave the same on their right side).

The goal is not equal distance between letters. It is equal apparent area of white, so the rhythm of strokes stays even. Round letters sit closer than straight ones for the same reason.

## 3. The pairs that fall apart

Without kerning, these open visible holes. They are the first thing to look at in any font.

| Group | Pairs | Why |
|---|---|---|
| Diagonal with diagonal | AV AW AY VA WA YA, av aw ay va wa ya | opposite slants leave a parallelogram of white |
| Diagonal with round | AO AC AU OV OW OY DY, ov ow oy ev ew ey | slant against curve |
| T with anything short | To Ta Te Tr Tu Ty Tw Tc, AT TA LT | the arm of T overhangs empty space |
| V, W, Y with lowercase | Va Ve Vo Vu, Wa We Wo, Ya Ye Yo Yu | lowercase sits under the spread arms |
| F and P with lowercase or A | Fa Fe Fo, Pa Pe Po, FA PA | open space under the arm or bowl |
| L with tall right-hand shapes | LT LV LW LY L' | L is empty above its foot |
| K, R, k with round | KO Ko Ky, RT RV RY, ky | legs and arms open outward |
| r with anything | ry rv rw ra ro re rc rg, r. r, | the arm of r leaves a gap; the worst lowercase offender |
| f with what follows | fa fo ff f. f, and f) f" f? which can collide | the hook of f overhangs |
| Punctuation after overhangs | T. T, V. V, W. W, Y. Y, P. P, F. F, r. v. w. y. 7. 7, | period and comma sit in an empty corner |
| Quotes with A or L | A' 'A L' "A A" | the quote floats over the slope |
| Hyphen and dash | T- Y- V- -T -Y -V | the dash slides under the arm |
| Figures | 17 71 74 47, 1 next to anything in proportional figures | 1 and 7 are narrow at the bottom, 4 has a gap at the top |

Words to test: AVATAR, WAVE, Yo-yo, Type, Tokyo, VoIP, Fry, Lyric, "Avery", 1974, P.O. Box, Kyoto, Tawny, WAY, LAY.

Pairs that can collide and need positive kerning or a ligature: f followed by i, l, b, h, k, ï, ), ], ", ?, !; gj, gy in some serifs; quotes after f.

## 4. Checking a font's kerning

```bash
python3 scripts/kerncheck.py Font.woff2                       # the classic pairs
python3 scripts/kerncheck.py Font.woff2 --text "AVATAR Type"  # your own words
python3 scripts/kerncheck.py Font.woff2 --preview pairs.png   # each pair without and with kerning
python3 scripts/kerncheck.py MyFont.ttf --suggest -o kern.json
```

For each pair the script shows the kern value in the font and how much wider than the font's normal rhythm the pair measures without kerning. The rhythm is taken from the font itself: HH, HO, OO for capitals and nn, no, oo for lowercase.

How to read it:

- **A font with no kerning at all** gets its wide pairs marked LOOSE. That is a real defect for a proportional text font. `fontcheck.py` warns about it too.
- **A font with kerning is never marked wrong.** Its unkerned pairs are only listed, widest first. Designers leave pairs alone on purpose (r followed by y is rarely kerned), and the measurement is a model. Look at the preview before concluding anything.
- **Monospace fonts** have no kerning by nature.
- `--suggest` proposes values that close the measured gap. Treat them as a first pass for your own font: set them, render, adjust by eye. Real fonts usually kern a little tighter than the model on diagonal pairs and leave straight-sided pairs alone.

## 5. Kerning in CSS

```css
font-kerning: normal;   /* use the font's kerning */
font-kerning: auto;     /* the default: browser decides; on at normal sizes, sometimes off for tiny text */
font-kerning: none;     /* off */
```

- Leave it on. Set `font-kerning: normal` on headings to be sure.
- **Kerning needs the font to have it.** A font with no kern data looks the same either way.
- **`letter-spacing` and kerning combine**, but ligatures are switched off by browsers when letter-spacing is not zero, which is correct.
- Subsetting can strip kerning: keep `--layout-features='*'` (or at least `kern`) with pyftsubset.
- `text-rendering: optimizeLegibility` forces kerning and ligatures at all sizes; it is rarely needed now and can be slow on long pages.

## 6. Kerning headlines and logos by hand

Font kerning is tuned for text sizes. At 80px and up, small unevenness shows, and a logo deserves individual attention.

- Kern from the worst pair inward. Fix the biggest hole first, then even out the rest to match it. Often that means opening tight pairs slightly, not only closing loose ones.
- Look at three letters at a time: cover the rest, check that the middle letter sits optically centered between its neighbors, move one step along.
- Turn it upside down or blur your eyes. You stop reading and see only shapes and gaps.
- On the web, wrap the letters in spans with `letter-spacing` or negative margin in em, so it scales. For a logo, convert to outlines and fix it for good.
- Straight next to straight is the widest gap; straight next to round is smaller; round next to round is the smallest. Keep that order.

## 7. Tracking (letter-spacing)

Tracking changes every gap by the same amount. Always in em, so it scales with the size.

| Text | letter-spacing |
|---|---|
| Lowercase body text | 0. Never track running lowercase |
| Small text, 12px and under | +0.01 to +0.03em if it looks cramped |
| Large headings, 32px and up | −0.01 to −0.03em; many fonts are spaced for text sizes and look loose when large |
| Very large display, 72px and up | up to −0.04em, by eye, checking that no pair touches |
| ALL CAPS | +0.05 to +0.12em. Capitals are spaced to sit next to lowercase and crowd each other in a row |
| Small caps | +0.03 to +0.08em |
| Long numbers, codes | +0.02 to +0.05em, with tabular figures |
| Condensed and bold display | less negative or none; they are tight already |
| Monospace | 0 |
| Script and connected fonts | 0, always; tracking breaks the joins |

Details:

- A variable font with an optical size axis, or a separate display cut, already tightens at large sizes. Do not add negative tracking on top without looking.
- Negative tracking on every heading by reflex (`-0.025em` everywhere) is a template habit. Decide per size and per font.
- Text on dark backgrounds looks tighter and bolder than it is. Add about 0.01em and consider one weight lighter.
- `letter-spacing` adds space after the last letter too, so tracked centered text sits slightly off-center. Compensate with a negative right margin or padding-left equal to the tracking.
- If the font has a `cpsp` feature (capital spacing), it applies the designer's own tracking for capitals; add less of your own.

## 8. Word spacing

The normal word space is about a quarter of an em. Leave `word-spacing` alone except:

- Tracked capitals need a little more word space to keep words apart: `word-spacing: 0.1em`.
- Tight display headings sometimes look better with slightly less: `-0.02em` to `-0.05em`.
- Justified text stretches word spaces. Without hyphenation it creates rivers of white running down the paragraph. Use `hyphens: auto` with the right `lang`, or do not justify on the web.
- WCAG 1.4.12: layouts must survive the user setting word spacing to 0.16em and letter spacing to 0.12em.

## 9. Common mistakes

| Mistake | Fix |
|---|---|
| Letter-spacing lowercase body text to look "airy" | set it back to 0; add line height or size instead |
| All-caps labels with no tracking | +0.05 to +0.1em |
| Wide tracking on tiny all-caps text until it is unreadable | fewer of them, larger, less tracking |
| The same negative tracking on all headings | scale it with size; none below about 24px |
| Tracking a script font | never |
| Font without kerning used for headlines | pick another font, or kern the headline by hand |
| Trusting `text-align: justify` without hyphenation | align left |
| Kerning removed by an aggressive subset | keep layout features when subsetting |
| Fake spacing with spaces or `&nbsp;` between letters | use `letter-spacing` |
