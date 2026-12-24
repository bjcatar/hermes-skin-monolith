# Monolith

Monolith is a pure-CSS dark skin for Hermes Desktop. It is a single YAML file in `~/.hermes/skins/`, so it survives Hermes updates without patching the app.

## Install

```bash
mkdir -p ~/.hermes/skins && curl -fsSL https://raw.githubusercontent.com/bjcatar/hermes-skin-monolith/main/monolith.yaml -o ~/.hermes/skins/monolith.yaml
```

Then select it in Hermes Desktop with `/skin monolith`, or set `display.skin: monolith` in your Hermes config.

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
