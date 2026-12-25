# Monolith

Monolith is a pure-CSS dark theme for Hermes Desktop. Install it either as a single skin file in `~/.hermes/skins/` (works in both CLI and Desktop) or as a standalone Hermes Desktop plugin — either way it survives Hermes updates without patching the app.

## Preview

### After (Monolith)

![Hermes Desktop with Monolith skin](screenshots/after-monolith.png)

### Before (Hermes Desktop default)

![Hermes Desktop default redesign](screenshots/before-default.png)

## Install

### Option 1: One-line skin install (CLI + Desktop, instant)

```bash
mkdir -p ~/.hermes/skins && curl -fsSL https://github.com/bjcatar/hermes-skin-monolith/releases/latest/download/monolith.yaml -o ~/.hermes/skins/monolith.yaml
```

Then select it in Hermes Desktop with `/skin monolith`, or set `display.skin: monolith` in your Hermes config.

### Option 2: Hermes Plugin install (Desktop, supports `hermes plugins update`)

```bash
hermes plugins install bjcatar/hermes-skin-monolith --enable
```

Then toggle **Monolith** on in **Hermes Market → Installed** and select **Monolith** in **Settings → Appearance** (or `/skin monolith`).

> If both `~/.hermes/skins/monolith.yaml` and the plugin are installed, `monolith.yaml` takes precedence.

## Features

- High-contrast, flat sidebar with brighter device, agent, and chat labels.
- Device online-status dots in a distinct shape per device (circle, rounded square, diamond, hexagon); the status color is unchanged.
- Agent avatars drawn as chubby, colorful shapes with white tilted pill eyes: 13 silhouettes (circle, cloud, squircle, four-point star, clover, heart, scalloped badge, drop, bean, triangle, pentagon, splat, hexagon) picked by each agent's artwork index (last digit, with odd/even leading digits remapping some indexes onto the last three shapes so all 13 spread across 0–255), with a small per-index tilt and a mirrored twist for inverted avatars. Each shape is filled with the agent's own color, so changing color or artwork in Settings updates it. Luminous yellow, cyan and green avatars get dark ink eyes; the others keep white eyes with a soft drop shadow, and blue gets a slight lift so it reads on the dark sidebar.
- Custom uploaded agent photos are never overridden; they render as uploaded.
- Group chat rows drop the redundant left tile and let the real member faces under the title (`21px`) identify the room; group chat headers keep each member's own face, unclipped.
- Bold `28px` avatars in sidebar and session-picker rows. The first agent of each device (for example a pinned agent) gets an elevated lead card: a `34px` avatar, a `600`-weight name, a rounded card faintly tinted with its own mask color, and a hairline divider below its group; Avatar Picker and Settings previews keep their native size.
- Pure-CSS avatar life on drawn shapes only (never uploaded photos): staggered blinks and occasional eye glances, timed per artwork index so bots never blink in unison; a playful hop, wiggle and eye roll on hover or for the selected agent. Idle bodies stay still, and all of it switches off under `prefers-reduced-motion: reduce`.
- Quiet monochrome project folder rows under agents: a hairline connector, muted names that brighten on hover or when expanded, and a soft duo-tone filled `16px` zinc folder (no box) that brightens with the name.
- Lean status cues: pale-blue working spinner and label, amber "Needs input" pill, green unread dot with a bold white title.
- Crisp vector icons in place of the retro pixel-art set.
- Slate-blue user bubbles on the right; assistant replies in uniform 90%-width bubbles on the left with aligned footer actions.
- Compact chips for sent file attachments.
- Wider "File not found" dialog with a 12px monospace path that wraps cleanly, no sideways scroll.

Verified build: `monolith.yaml` is 34,031 bytes (SHA256 `5227dd2311fe`); its CSS is 32,650 characters (32,650 bytes), 118 under the 32,768 limit. `desktop/plugin.js` is generated from the same `src/` files.

## Layout

| Path | Purpose |
| --- | --- |
| `monolith.yaml` | The installable skin file for `~/.hermes/skins/`. |
| `plugin.yaml` | Hermes Desktop standalone plugin manifest. |
| `desktop/plugin.js` | Generated `THEMES_AREA` Desktop plugin bundle (do not edit by hand). |
| `src/meta.yaml` | Everything in the skin except the CSS (name, colors, branding). |
| `src/monolith.css` | The skin's CSS, kept readable for editing. |
| `scripts/build.py` | Builds `monolith.yaml` and `desktop/plugin.js` from `src/` and checks the CSS size cap. |

## Editing

Edit `src/monolith.css` or `src/meta.yaml`, then:

```bash
python3 scripts/build.py --dry-run   # show the minified CSS size and remaining headroom
python3 scripts/build.py             # write monolith.yaml and desktop/plugin.js (minified CSS)
python3 scripts/build.py --check     # validate monolith.yaml, desktop/plugin.js, plugin.yaml, and branding
```

Hermes Desktop injects at most 32,768 characters of `customCSS`; anything past that is cut off silently. `--check` fails if the CSS reaches that limit. Requires Python 3 and PyYAML (`pip install pyyaml`).

## License

MIT
