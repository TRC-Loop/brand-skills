# brand-skills

A Claude Code plugin marketplace for branding, logo and SVG skills.

## Install

Add the marketplace:

```
/plugin marketplace add TRC-Loop/brand-skills
```

Then install a skill:

```
/plugin install <skill-name>@brand-skills
```

## Plugins

| Plugin | What it does |
|---|---|
| `svg-craft` | Draw clean, defect-free SVGs: computed geometry, a linter, a rendered contact sheet, an optimizer |
| `color-craft` | Themes, scales, harmonies, gradients and chart palettes in OKLCH, with WCAG, APCA and color-blind checks |
| `type-craft` | Font picking beyond the overused defaults, type scales, kerning checks, self-hosted web fonts, a typography linter and a font builder |
| `prose-craft` | Copy, docs and messages that read as written by a person: checks for stock phrases, overused model vocabulary, formulaic structures, hidden characters and chatbot leftovers, with voice matching, in seven languages |

All need Python 3.8+. svg-craft, color-craft and prose-craft use the standard library only; type-craft's font scripts need `pip install fonttools brotli` (its CSS scripts do not). For rendered previews install `rsvg-convert` (librsvg) or `pip install cairosvg`.

## Layout

Each skill ships as its own plugin, so people can install only the ones they want.

```
.claude-plugin/
  marketplace.json        # lists every plugin in this marketplace
plugins/
  <skill-name>/
    .claude-plugin/
      plugin.json         # plugin name, description, version
    skills/
      <skill-name>/
        SKILL.md          # the skill itself
        ...               # optional scripts, references, assets
```

## Adding a skill

1. Create `plugins/<skill-name>/.claude-plugin/plugin.json`:

   ```json
   {
     "name": "<skill-name>",
     "description": "What the skill does",
     "version": "0.1.0"
   }
   ```

2. Add `plugins/<skill-name>/skills/<skill-name>/SKILL.md` with frontmatter:

   ```markdown
   ---
   name: <skill-name>
   description: What it does and when Claude should use it
   ---

   Instructions for Claude.
   ```

3. Register it in `.claude-plugin/marketplace.json` under `plugins`:

   ```json
   {
     "name": "<skill-name>",
     "source": "./plugins/<skill-name>",
     "description": "What the skill does"
   }
   ```

4. Commit and push. Users pick it up with `/plugin marketplace update brand-skills`.
