# Monolith

Monolith is a pure-CSS dark skin for Hermes Desktop. It is a single YAML file in `~/.hermes/skins/`, so it survives Hermes updates without patching the app.

## Preview

### After (Monolith)

![Hermes Desktop with Monolith skin](screenshots/after-monolith.png)

### Before (Hermes Desktop default)

![Hermes Desktop default redesign](screenshots/before-default.png)

## Install

```bash
mkdir -p ~/.hermes/skins && curl -fsSL https://raw.githubusercontent.com/bjcatar/hermes-skin-monolith/main/monolith.yaml -o ~/.hermes/skins/monolith.yaml
```

Then select it in Hermes Desktop with `/skin monolith`, or set `display.skin: monolith` in your Hermes config.

## Features

- High-contrast, flat sidebar with brighter device, agent, and chat labels.
- Device online-status dots in a distinct shape per device (circle, rounded square, diamond, hexagon); the status color is unchanged.
- Agent avatars drawn as chubby, colorful shapes with white tilted pill eyes: 13 silhouettes (circle, cloud, squircle, four-point star, clover, heart, scalloped badge, drop, bean, triangle, pentagon, splat, hexagon) picked by each agent's artwork index, with a small per-index tilt and a mirrored twist for inverted avatars. Each shape is filled with the agent's own color, so changing color or artwork in Settings updates it.
- Custom uploaded agent photos are never overridden; they render as uploaded.
- Group chats in the sidebar show two overlapping shapes with eyes, in a different color per row; group chat headers keep each member's own face, unclipped.
- Compact `20px` avatars in sidebar and session-picker rows; Avatar Picker and Settings previews keep their native size.
- Lean status cues: pale-blue working spinner and label, amber "Needs input" pill, green unread dot with a bold white title.
- Crisp vector icons in place of the retro pixel-art set.
- Slate-blue user bubbles on the right; assistant replies in uniform 90%-width bubbles on the left.
- Compact chips for sent file attachments.
- Wider "File not found" dialog with a 12px monospace path that wraps cleanly, no sideways scroll.

Verified build: `monolith.yaml` is 32,953 bytes; its CSS is 31,572 bytes, 1,196 bytes under the 32,768 limit.

## Layout

| Path | Purpose |
| --- | --- |
| `monolith.yaml` | The installable skin. |
| `src/meta.yaml` | Everything in the skin except the CSS (name, colors, branding). |
| `src/monolith.css` | The skin's CSS, kept readable for editing. |
| `scripts/build.py` | Builds `monolith.yaml` from `src/` and checks the CSS size cap. |

## Editing

Edit `src/monolith.css` or `src/meta.yaml`, then:

```bash
python3 scripts/build.py --dry-run   # show the minified CSS size and remaining headroom
python3 scripts/build.py             # write monolith.yaml (minified CSS)
python3 scripts/build.py --check     # validate monolith.yaml
```

Hermes Desktop injects at most 32,768 characters of `customCSS`; anything past that is cut off silently. `--check` fails if the CSS reaches that limit. Requires Python 3 and PyYAML (`pip install pyyaml`).

## License

MIT
