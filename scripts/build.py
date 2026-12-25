#!/usr/bin/env python3
"""Build and check the Monolith skin for Hermes Desktop.

  python3 scripts/build.py --check      validate monolith.yaml (YAML, CSS size cap, branding)
  python3 scripts/build.py --dry-run    minify src/monolith.css and report size/headroom (writes nothing)
  python3 scripts/build.py              write monolith.yaml from src/meta.yaml + minified src/monolith.css

The CSS cap is 32,768 (32 KiB), checked in both characters and UTF-8 bytes.
Requires Python 3 and PyYAML.
"""
import argparse
import hashlib
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SKIN = ROOT / "monolith.yaml"
META = ROOT / "src" / "meta.yaml"
CSS = ROOT / "src" / "monolith.css"
CAP = 32768
# Built from code points so the word itself never appears in this repo.
BRAND = re.compile("".join(map(chr, (103, 114, 111, 107))), re.IGNORECASE)
SKIP_DIRS = {".git"}
TEXT_SUFFIXES = {".yaml", ".yml", ".css", ".md", ".py", ".txt", ".json", ".toml", ".sh", ""}


def minify(css: str) -> str:
    """Strip comments and insignificant whitespace. Quoted strings and url(...) are copied verbatim.

    Afterwards, quotes are dropped from attribute selector values that are plain identifiers,
    and the space before !important is removed. Then leading zeros are dropped from
    fractions (0.5 -> .5, -0.5 -> -.5), 0px becomes 0, #rrggbb becomes #rgb when each pair
    repeats, transparent becomes #0000, private --gb-* custom properties get short names, and spaces around selector combinators (>, +, ~) are removed."""
    out = []
    i, n = 0, len(css)
    pending_ws = False

    def last():
        return out[-1][-1] if out and out[-1] else ""

    while i < n:
        c = css[i]
        if c in "\"'":
            q = c
            j = i + 1
            while j < n and css[j] != q:
                j += 2 if css[j] == "\\" else 1
            j = min(j + 1, n)
            if pending_ws and last() not in "{};,(" and last() != "":
                out.append(" ")
            pending_ws = False
            out.append(css[i:j])
            i = j
            continue
        if css.startswith("/*", i):
            j = css.find("*/", i + 2)
            i = n if j == -1 else j + 2
            pending_ws = True
            continue
        if css.startswith("url(", i) and not (i > 0 and (css[i - 1].isalnum() or css[i - 1] in "-_")):
            k = i + 4
            while k < n and css[k].isspace():
                k += 1
            j = k
            if k < n and css[k] in "\"'":
                # quoted urls may contain ")" (e.g. SVG transforms), so skip to the closing quote first
                j = k + 1
                while j < n and css[j] != css[k]:
                    j += 2 if css[j] == "\\" else 1
            j = css.find(")", j)
            j = n if j == -1 else j + 1
            inner = css[i + 4 : j - 1].strip() if j > i + 4 else ""
            if inner[:1] in ("\"", "'"):
                tok = css[i:j]
            else:
                tok = "url(" + inner + ")"
            if pending_ws and last() not in "{};,(" and last() != "":
                out.append(" ")
            pending_ws = False
            out.append(tok)
            i = j
            continue
        if c.isspace():
            pending_ws = True
            i += 1
            continue
        if c in "{};,)":
            pending_ws = False
            while out and out[-1] == " ":
                out.pop()
            # drop the semicolon right before a closing brace
            if c == "}" and out and out[-1].endswith(";"):
                out[-1] = out[-1][:-1]
                if not out[-1]:
                    out.pop()
            out.append(c)
            i += 1
            continue
        if pending_ws and last() not in "{};,(: " and last() != "":
            out.append(" ")
        pending_ws = False
        out.append(c)
        i += 1
    css = strip_important_space(unquote_attr_selectors("".join(out).strip()))
    return shorten_values(css) + "\n"


_ATTR_QUOTED = re.compile(r"\[([\w-]+)([~|^$*]?=)(['\"])(.*?)\3\]")
_PLAIN_IDENT = re.compile(r"-?[_a-zA-Z][_a-zA-Z0-9-]*")
_URL_QUOTED = re.compile(r"""url\("(?:[^"\\]|\\.)*"\)|url\('(?:[^'\\]|\\.)*'\)""")


def unquote_attr_selectors(css: str) -> str:
    """Drop quotes around attribute selector values that are plain CSS identifiers
    ([data-slot='sidebar'] -> [data-slot=sidebar]). Values with spaces or symbols, and
    quoted url("...") values, are left untouched."""

    def repl(m):
        value = m.group(4)
        if _PLAIN_IDENT.fullmatch(value):
            return f"[{m.group(1)}{m.group(2)}{value}]"
        return m.group(0)

    parts = _URL_QUOTED.split(css)
    urls = _URL_QUOTED.findall(css)
    out = []
    for i, part in enumerate(parts):
        out.append(_ATTR_QUOTED.sub(repl, part))
        if i < len(urls):
            out.append(urls[i])
    return "".join(out)


_QUOTED_OR_URL = re.compile(
    r"""url\("(?:[^"\\]|\\.)*"\)|url\('(?:[^'\\]|\\.)*'\)|"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'"""
)


def strip_important_space(css: str) -> str:
    """Drop the space before !important (color:red !important -> color:red!important).
    Quoted strings and url(...) are left untouched."""
    parts = _QUOTED_OR_URL.split(css)
    kept = _QUOTED_OR_URL.findall(css)
    out = []
    for i, part in enumerate(parts):
        out.append(part.replace(" !important", "!important"))
        if i < len(kept):
            out.append(kept[i])
    return "".join(out)


def _outside_strings(css: str, fn) -> str:
    """Apply fn to the parts of css outside quoted strings and url(...)."""
    parts = _QUOTED_OR_URL.split(css)
    kept = _QUOTED_OR_URL.findall(css)
    out = []
    for i, part in enumerate(parts):
        out.append(fn(part))
        if i < len(kept):
            out.append(kept[i])
    return "".join(out)


def _short_hex(m):
    h = m.group(0)
    body = h[1:]
    if len(body) in (6, 8) and all(body[i].lower() == body[i + 1].lower() for i in range(0, len(body), 2)):
        return "#" + "".join(body[i] for i in range(0, len(body), 2))
    return h


def _combinator_spaces(css: str) -> str:
    """Remove spaces around >, + and ~ in selector preludes only (never in declaration values,
    so calc(a + b) keeps its required spaces)."""
    res, last = [], 0
    for m in re.finditer(r"\{", css):
        j = m.start()
        k = max(css.rfind("}", 0, j), css.rfind(";", 0, j), css.rfind("{", 0, j)) + 1
        pre = css[k:j]
        res.append(css[last:k])
        res.append(pre if pre.lstrip().startswith("@") else re.sub(r"\s*([>+~])\s*", r"\1", pre))
        last = j
    res.append(css[last:])
    return "".join(res)


def shorten_values(css: str) -> str:
    css = _outside_strings(css, lambda s: re.sub(r"(?<![\w.#])0(\.\d+)", r"\1", s))
    css = _outside_strings(css, lambda s: re.sub(r"(?<![\w.\-#])0px\b", "0", s))
    css = _outside_strings(css, lambda s: re.sub(r"#[0-9a-fA-F]+\b", _short_hex, s))
    css = _outside_strings(css, lambda s: re.sub(r"(?<![\w-])transparent(?![\w-])", "#0000", s))
    css = _outside_strings(css, _combinator_spaces)
    return _outside_strings(css, _short_private_vars(css))


def _short_private_vars(css: str):
    """Rename the skin-private --gb-* custom properties to --za, --zb, ... (most used first).
    Nothing outside this stylesheet reads them, so the rename is safe."""
    pat = re.compile(r"--gb-[\w-]+")
    counts = {}
    for name in pat.findall("".join(_QUOTED_OR_URL.split(css))):
        counts[name] = counts.get(name, 0) + 1
    names = sorted(counts, key=lambda n: (-counts[n], n))
    if len(names) > 26:
        sys.exit("too many --gb-* properties to shorten")
    table = {n: "--z" + chr(97 + i) for i, n in enumerate(names)}
    return lambda s: pat.sub(lambda m: table[m.group(0)], s)


def assemble(css: str) -> str:
    meta = META.read_text(encoding="utf-8")
    if not meta.endswith("customCSS: |\n"):
        sys.exit("src/meta.yaml must end with 'customCSS: |'")
    body = "".join(("  " + line if line.strip() else line) for line in css.splitlines(keepends=True))
    return meta + body


def brand_hits():
    hits = []
    for p in sorted(ROOT.rglob("*")):
        if any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts):
            continue
        if BRAND.search(p.name):
            hits.append(f"{p.relative_to(ROOT)} (filename)")
        if p.is_file() and p.suffix.lower() in TEXT_SUFFIXES:
            try:
                text = p.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            k = len(BRAND.findall(text))
            if k:
                hits.append(f"{p.relative_to(ROOT)} ({k})")
    return hits


def check() -> int:
    raw = SKIN.read_bytes()
    ok = True
    try:
        doc = yaml.safe_load(raw.decode("utf-8"))
    except yaml.YAMLError as e:
        print(f"YAML parse: FAIL ({e})")
        return 1
    css = doc.get("customCSS", "") if isinstance(doc, dict) else ""
    chars, nbytes = len(css), len(css.encode("utf-8"))
    print(f"YAML parse: ok (name={doc.get('name')!r})")
    print(f"total bytes: {len(raw)}")
    print(f"CSS chars: {chars} / {CAP}  headroom: {CAP - chars}")
    print(f"CSS bytes: {nbytes} / {CAP}  headroom: {CAP - nbytes}")
    if chars >= CAP or nbytes >= CAP:
        ok = False
        print("CSS size cap: FAIL")
    else:
        print("CSS size cap: ok")
    hits = brand_hits()
    print("branding check: " + ("ok (0 matches)" if not hits else "FAIL " + ", ".join(hits)))
    ok = ok and not hits
    print(f"SHA256: {hashlib.sha256(raw).hexdigest()}")
    return 0 if ok else 1


def build(dry_run: bool) -> int:
    src = CSS.read_text(encoding="utf-8")
    mini = minify(src)
    current = yaml.safe_load(SKIN.read_text(encoding="utf-8")).get("customCSS", "")
    cur_b = len(current.encode("utf-8"))
    min_c, min_b = len(mini), len(mini.encode("utf-8"))
    built = assemble(mini)
    print(f"src/monolith.css: {len(src)} chars, {len(src.encode('utf-8'))} bytes")
    print(f"current monolith.yaml CSS: {len(current)} chars, {cur_b} bytes, headroom {CAP - cur_b} bytes")
    print(f"minified CSS: {min_c} chars, {min_b} bytes, headroom {CAP - min_b} bytes")
    print(f"headroom gained vs current: {cur_b - min_b} bytes")
    print(f"built monolith.yaml would be {len(built.encode('utf-8'))} bytes, SHA256 {hashlib.sha256(built.encode('utf-8')).hexdigest()}")
    if min_c >= CAP or min_b >= CAP:
        print("CSS size cap: FAIL")
        return 1
    if dry_run:
        print("dry run: monolith.yaml not written")
    else:
        SKIN.write_text(built, encoding="utf-8")
        print("wrote monolith.yaml")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--check", action="store_true", help="validate monolith.yaml")
    g.add_argument("--dry-run", action="store_true", help="report minified size without writing")
    a = ap.parse_args()
    return check() if a.check else build(a.dry_run)


if __name__ == "__main__":
    sys.exit(main())
