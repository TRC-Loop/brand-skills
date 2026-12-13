<p align="center">
  <img src="docs/banner.svg" alt="brand-skills: agent skills for logos, color, type and copy" width="100%">
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#svg-craft">svg-craft</a> ·
  <a href="#color-craft">color-craft</a> ·
  <a href="#type-craft">type-craft</a> ·
  <a href="#prose-craft">prose-craft</a> ·
  <a href="#other-agents">Other agents</a>
</p>

Four skills that teach Claude and other coding agents the craft behind a brand: drawing clean SVG logos and icons, building color systems that pass contrast checks, choosing and setting type, and writing copy that sounds like a person wrote it.

Each skill pairs written guidance with small command-line tools. The agent doesn't only follow advice. It draws, runs a linter, renders a preview, looks at the result, and fixes what it finds. The tools are plain Python, so they run anywhere the agent has a shell.

| Skill | What you get | Ask for things like |
|---|---|---|
| [**svg-craft**](#svg-craft) | SVGs with computed geometry, a linter for visual defects, rendered contact sheets, an optimizer | "Draw a speech-bubble icon on a 24px grid" |
| [**color-craft**](#color-craft) | Themes, scales, harmonies, gradients, chart palettes and dark modes in OKLCH, with WCAG, APCA and color-blind checks | "Build a light and dark theme from #c2410c" |
| [**type-craft**](#type-craft) | Font picks beyond the usual defaults, type scales, kerning checks, `@font-face` for self-hosting, a typography linter | "Pick a body font that isn't Inter and give me a fluid type scale" |
| [**prose-craft**](#prose-craft) | Checks for stock phrases, overused model vocabulary, formulaic structure, hidden characters and chatbot leftovers, in seven languages | "Rewrite this landing page so it doesn't sound like AI" |

## Install

### Claude Code

Install all four skills in one step:

```
/plugin install all-skills --marketplace TRC-Loop/brand-skills
```

Or add the marketplace once and pick the skills you want:

```
/plugin marketplace add TRC-Loop/brand-skills
/plugin install svg-craft@brand-skills
/plugin install color-craft@brand-skills
/plugin install type-craft@brand-skills
/plugin install prose-craft@brand-skills
```

The same commands work from your terminal as `claude plugin install ...`. Add `--scope project` to install for one repository, so everyone who clones it gets the skills too.

There is nothing to call afterwards. Claude loads a skill when your request fits it, so "make me a logo" brings in svg-craft by itself. If a new skill doesn't show up, run `/reload-plugins`.

To get updates:

```
/plugin marketplace update brand-skills
```

### Claude.ai and the Claude desktop app

1. Download this repository ([zip](https://github.com/TRC-Loop/brand-skills/archive/refs/heads/main.zip)) and unpack it.
2. Zip the folder of the skill you want. For svg-craft:

   ```bash
   cd brand-skills-main/plugins/svg-craft/skills
   zip -r svg-craft.zip svg-craft
   ```

3. In Claude, open **Plugins** in the sidebar, choose **Add**, then **Upload plugin**, and pick the zip. In older versions of the app, it's **Customize > Skills > Upload a skill**.

Skills need **Create and edit files** switched on under Settings > Capabilities. On Team and Enterprise plans, an owner may have to allow skills first.

### Other agents

The skills follow the open [Agent Skills](https://agentskills.io) format, so they work in any agent that reads `SKILL.md` folders. The quickest route is [`npx skills`](https://github.com/vercel-labs/skills), which finds all four skills in this repo:

```bash
npx skills add TRC-Loop/brand-skills                     # pick skills and agents interactively
npx skills add TRC-Loop/brand-skills --skill svg-craft   # just one
```

Or clone the repo and copy the skill folders to where your agent looks for them:

```bash
git clone https://github.com/TRC-Loop/brand-skills
mkdir -p ~/.agents/skills
cp -R brand-skills/plugins/*/skills/* ~/.agents/skills/
```

| Agent | For you, in every project | For one project |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| OpenAI Codex | `~/.agents/skills/` | `.agents/skills/` |
| GitHub Copilot, VS Code | `~/.copilot/skills/` or `~/.agents/skills/` | `.github/skills/` or `.agents/skills/` |
| Cursor / Grok Build | `~/.cursor/skills/` or `~/.agents/skills/` | `.cursor/skills/` or `.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` or `~/.agents/skills/` | `.gemini/skills/` or `.agents/skills/` |

Codex, Copilot, Cursor and Gemini CLI all read `~/.agents/skills/`, so one copy there serves all of them. Gemini CLI can also install straight from GitHub:

```bash
gemini skills install https://github.com/TRC-Loop/brand-skills.git --path plugins/svg-craft/skills/svg-craft
```

### Requirements

Python 3.8 or newer. Everything runs on the standard library, with two optional extras:

- **Rendered previews** (contact sheets, theme boards, specimens) need `rsvg-convert` (`brew install librsvg` or `apt install librsvg2-bin`) or `pip install cairosvg`. Without either, the scripts write SVG previews and say so.
- **type-craft's font tools**, which read, check and build font files, need `pip install fonttools brotli`. Its CSS tools don't.

## svg-craft

Hand-written SVG goes wrong in ways that are easy to miss: a stroke clipped at the edge of the canvas, two lines that almost line up, a kink where two curves meet. svg-craft makes the agent plan shapes as numbers on a grid, then check its work before you see it.

**Ask for** icons, logos, badges, illustrations and diagrams, or "clean up this SVG".

Here is a 24px chat icon with two mistakes in it ([source](docs/svg-craft-example.svg)). The frame touches the edge of the canvas, and one line ends at `16.13` instead of `16`:

```
$ python3 scripts/lint.py chat.svg
ERROR stroke-clipped    rect[1]: stroke is clipped by the viewBox; inset the shape by half the stroke width (1)
WARN  near-aligned      path[1] / path[2]: center x edges differ by 0.07; align them exactly or separate them clearly
...
1 error(s), 3 warning(s), 0 note(s)
```

Then the agent renders a contact sheet and looks at it. The frame's cut-off corners show at every size, and the pixel zooms show how the icon holds up at 16 and 32px:

<p align="center"><img src="docs/svg-craft-sheet.png" alt="svg-craft contact sheet: the icon large, at 16 to 128px on light and dark, and zoomed pixel views" width="720"></p>

| Tool | What it does |
|---|---|
| `lint.py` | Finds clipped strokes, near-misses in alignment, kinks, stray points, hidden overlaps and similar defects |
| `render.py` | Contact sheet: a large view, 16 to 128px on light and dark, and pixel zooms |
| `optimize.py` | Rounds and minifies, keeping a readable copy, and checks the result renders the same |
| `pathdata.py`, `stats.awk`, `round.awk` | Path parsing, size statistics, quick coordinate rounding |

## color-craft

color-craft builds palettes in OKLCH, where equal steps look equal. It checks every text and background pair against WCAG 2 and APCA, and simulates the common kinds of color blindness.

**Ask for** a theme from a brand color, a Tailwind or Radix scale, chart colors, a gradient without banding, a dark mode for an existing site, or "check the contrast in this CSS".

One seed color gives a full light and dark theme, with every pair checked:

```
$ python3 scripts/theme.py "#c2410c"
#   ok   text on background: 16.89:1 (needs 4.5:1), apca lc 101
#   ok   text-muted on surface-2: 4.54:1 (needs 4.5:1), apca lc 65
#   ok   on-primary on primary: 4.95:1 (needs 4.5:1), apca lc -76
...
```

<p align="center"><img src="docs/color-craft-theme.png" alt="color-craft theme preview: light and dark interface samples and every token as a labeled swatch" width="560"></p>

When a pair fails, it suggests the closest color that passes:

```
$ python3 scripts/contrast.py "#9ca3af" "#ffffff" --fix
FAIL #9ca3af on #ffffff  2.54:1 (needs 4.5:1 for body text)
     fix: #717782  oklch(56.8% 0.019 261.3)  (4.50:1)
```

It also knows the color habits that make a site look generated, and points them out: the indigo-to-purple gradient, Tailwind's default indigo on slate, neon glows on black, frosted-glass cards, and badges in every color of the rainbow.

| Tool | What it does |
|---|---|
| `theme.py` | A light and dark interface theme from one seed color, with every pair checked |
| `scale.py`, `harmony.py` | Tailwind, Radix and Material scales; complementary, triadic and other harmonies |
| `gradient.py` | Gradients interpolated in OKLCH, with advice on banding and grain |
| `dataviz.py` | Categorical, sequential and diverging chart palettes, checked for color blindness |
| `darkmode.py` | A dark mode derived from an existing light theme in CSS, shadcn format or JSON |
| `contrast.py`, `cvd.py` | Contrast checks with fixes; color-blindness simulation |
| `audit.py` | Every color in a codebase: near-duplicates, inconsistencies, generated-look habits |
| `preview.py`, `convert.py` | Rendered previews; conversion between hex, rgb, hsl, oklch and P3 |

Themes export to CSS variables, Tailwind, SCSS, JSON, Figma tokens and more, with optional Display P3 values for wide-gamut screens.

## type-craft

type-craft covers choosing fonts, sizing and spacing them, loading them on the web, and checking the result.

**Ask for** a font pairing, an alternative to Inter or Roboto, a type scale, line height and line length, `@font-face` rules, fallback fonts that stop layout shift, or "review the typography in this CSS".

It suggests fonts by role and character, instead of the same few defaults:

```
$ python3 scripts/fontpick.py --instead Inter
Reddit Sans  [sans, neo-grotesque]
    product sans made for dense interfaces
Inclusive Sans  [sans, humanist]
    highly legible text sans with clear letter differences
Schibsted Grotesk  [sans, grotesque]
    news-brand grotesque, sturdy in headlines and text
```

For any font file, it renders a specimen with the metrics, a size ladder, text set at real reading widths, and the OpenType features the font supports:

<p align="center"><img src="docs/type-craft-specimen.png" alt="type-craft specimen of Familjen Grotesk: metrics, size ladder, text blocks and feature list" width="720"></p>

| Tool | What it does |
|---|---|
| `fontpick.py` | Font suggestions by class, tone and use, and alternatives to overused fonts |
| `scale.py`, `typecalc.py` | Modular and fluid `clamp()` scales; line height, line length and reading distance |
| `lint.py` | A typography linter for CSS and HTML: tiny text, long lines, letter-spaced lowercase, faux bold and more |
| `fontface.py`, `fallback.py` | `@font-face` rules for self-hosting; metric-matched fallbacks against layout shift |
| `fontinfo.py`, `features.py`, `specimen.py` | What a font file contains, which features it has, and how it looks |
| `kerncheck.py`, `fontcheck.py`, `buildfont.py` | Kerning previews, outline checks, and building a font from SVG letters |

## prose-craft

prose-craft helps the agent write like a person with something to say. It catches the habits that make text read as generated: stock openers, the vocabulary every model overuses, "it's not X, it's Y", runs of one-word sentences, and hype with no numbers behind it.

**Ask for** READMEs, docs, landing pages, emails and commit messages, or "this sounds like ChatGPT, fix it".

```
$ python3 scripts/lint.py launch.md
  WARN  ai-vocabulary: 5 overused words, 5 uses (217.4 per 1,000 words). do not swap in synonyms; say the specific thing each one covers up, or cut it
        line 1: empowering x1 (corporate); fast-paced x1 (all models); game-changer x1 (hype); landscape x1 (GPT-4 era, 2023-24); seamlessly x1 (hype)
  WARN  staccato: single words set as sentences for drama. write the sentence
        line 1: Speed. Simplicity. Scale.
  WARN  stock-opener: an opening that fits any topic. start with the specific thing
        line 1: In today's fast-paced
  ...
  0 error(s), 5 warning(s), 1 note(s)
```

| Before | After |
|---|---|
| In today's fast-paced digital landscape, our new sync engine isn't just faster, it's a game-changer, seamlessly empowering teams to collaborate. Speed. Simplicity. Scale. | The new sync engine sends only the changed blocks of a file. Saving a 40 MB design file now uploads about 300 KB and finishes in under a second, down from 12 seconds. |
| 5 warnings, 1 note | No findings |

The rewrite passes because it says something specific, not because it swapped in different words.

| Tool | What it does |
|---|---|
| `lint.py` | Stock phrases, overused vocabulary by model and era, formulaic structures; modes for docs, blogs, email and commit messages |
| `hidden.py` | Invisible characters, hidden text, citation debris and chatbot leftovers; `--fix` writes a cleaned copy |
| `voice.py` | Builds a profile from someone's own writing and compares drafts against it |
| `stats.py`, `counts.awk` | Sentence rhythm, punctuation habits and quick counts |

The pattern lists cover English, German, French, Spanish, Italian, Dutch and Portuguese. It's a style tool: it can't tell who wrote a text, and it won't help hide that a text was generated where someone has a right to know.

## How this repo is organized

Each skill is its own plugin, so you install only what you need. `all-skills` bundles the four.

```
.claude-plugin/marketplace.json     the marketplace: each plugin, plus the all-skills bundle
plugins/<skill>/
  .claude-plugin/plugin.json        name, description, version
  skills/<skill>/
    SKILL.md                        what the agent reads first
    references/                     deeper guidance, read when needed
    scripts/                        the command-line tools
docs/                               images for this README
```

To add a skill, create `plugins/<name>/` with that layout, add it to `plugins` in `marketplace.json` and its path to the `all-skills` entry, then check the result:

```bash
claude plugin validate .
```

## License

[MIT](LICENSE)
