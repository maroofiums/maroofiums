"""Shared design tokens and helpers for the profile figures.

Every figure is rendered twice (light and dark) so the README can swap them
with <picture> and the GitHub colour scheme.
"""
import html
import textwrap

THEMES = {
    "light": dict(
        paper="#F1F3EE", card="#F7F8F5", grid="#DCE2DA", rule="#C5CDC4",
        ink="#1C2430", muted="#566273", accent="#1F4E79", hi="#23706A",
    ),
    "dark": dict(
        paper="#11161C", card="#161C23", grid="#1A222B", rule="#2B3541",
        ink="#E2E7EC", muted="#8E9AA8", accent="#86B4E0", hi="#6FCDC4",
    ),
}

SERIF = "Georgia, 'Times New Roman', 'DejaVu Serif', serif"
SANS = "system-ui, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"


def e(s):
    return html.escape(str(s), quote=True)


def wrap(s, width):
    return textwrap.wrap(s, width, break_long_words=False) or [""]


def lerp_hex(a, b, k):
    a = a.lstrip("#")
    b = b.lstrip("#")
    ca = [int(a[i:i + 2], 16) for i in (0, 2, 4)]
    cb = [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{round(x + (y - x) * k):02x}" for x, y in zip(ca, cb))


def frame(w, h, body, t, title, desc="", grid=False):
    """Wrap figure content in a paper-coloured, optionally gridded, rounded frame."""
    base = t["paper"] if grid else t["card"]
    grid_layer = (
        f'<rect width="{w}" height="{h}" rx="6" fill="url(#g)"/>' if grid else ""
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">\n'
        f'<title id="t">{e(title)}</title><desc id="d">{e(desc)}</desc>\n'
        f'<defs><pattern id="g" width="22" height="22" patternUnits="userSpaceOnUse">'
        f'<path d="M22 0H0V22" fill="none" stroke="{t["grid"]}" stroke-width="1"/>'
        f"</pattern></defs>\n"
        f'<rect width="{w}" height="{h}" rx="6" fill="{base}"/>\n'
        f"{grid_layer}\n"
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="6" fill="none" '
        f'stroke="{t["rule"]}"/>\n'
        f"{body}\n</svg>\n"
    )


def rich(parts):
    """Build inline tspans from a list of str / ('sub', s) / ('sup', s).

    Subscripts and superscripts are placed with dy offsets, which render the
    same in every SVG engine (baseline-shift support is uneven).
    """
    out = []
    off = 0.0
    shifts = {"sub": 4.0, "sup": -6.0}
    for p in parts:
        if isinstance(p, tuple):
            kind, txt = p
            target, size = shifts[kind], ' font-size="72%"'
        else:
            txt, target, size = p, 0.0, ""
        dy = target - off
        off = target
        dy_attr = f' dy="{dy:g}"' if dy else ""
        out.append(f"<tspan{dy_attr}{size}>{e(txt)}</tspan>")
    return "".join(out)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
