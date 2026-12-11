#!/usr/bin/env python3
"""Build the static figures: header, paper cards, project cards, stack table.

Run:  python scripts/build_assets.py
Edit the data blocks below, rerun, commit the files in assets/.
"""
import math
from pathlib import Path

from figlib import MONO, SANS, SERIF, THEMES, e, frame, rich, wrap, write

OUT = Path(__file__).resolve().parent.parent / "assets"

# ----------------------------------------------------------------------------
# Data
# ----------------------------------------------------------------------------
NAME = "Muhammad Maroof"
HANDLE = "@maroofiums"
TYPED = [
    "ML / AI engineer",
    "efficient inference and quantization",
    "local LLM agents and retrieval",
    "research on attention and code graphs",
]

PAPERS = [
    dict(
        slug="paper-astgraph",
        title="AST-Compressed Code Graphs for Gemma 4 Agents: What a Small Local "
              "Model Gains from a Budgeted Repository Map",
        venue="Zenodo preprint, 3 November 2026. Gemma 4 Developer Agent Paper Track.",
        eq=["max  \u03a3 s", ("sub", "i"), "x", ("sub", "i"),
            "   subject to   \u03a3 t", ("sub", "i"), "x", ("sub", "i"), " \u2264 B"],
        result="File Acc@1 of 0.527 at a 2,048-token budget, against 0.380 for "
               "snippet RAG (p = 0.004).",
        summary="Tree-sitter repository maps, packed under a token budget by score "
                "per token, let Gemma 4 E4B localize edited files on SWE-bench Lite "
                "with a single T4 GPU.",
    ),
    dict(
        slug="paper-querysmith",
        title="QuerySmith: Fine-Tuning Phi-4-mini for Text-to-SQL Generation with "
              "CPU-Efficient Partial-Residual Quantization",
        venue="Zenodo, 2026.",
        eq=["W\u0302 = Q(W) + U", ("sub", "r"), "\u03a3", ("sub", "r"), "V",
            ("sub", "r"), ("sup", "T"), ",    r = 8"],
        result="0.743 accuracy at 22.3 ms per token, 6.6\u00d7 faster and 4.2\u00d7 "
               "smaller than the FP32 baseline.",
        summary="Block quantization with a low-rank SVD correction of the residual, "
                "exported to Q4_K_M and served with llama.cpp on CPU.",
    ),
    dict(
        slug="paper-a3",
        title="An Empirical Study of Adaptive Activation Attention (A\u00b3)",
        venue="Zenodo preprint, May 2026, version 1.0.",
        eq=["f", ("sub", "\u03b8"), "(S, c) = softmax(S \u2299 G + B)"],
        result="The output is a valid distribution for every parameter setting, and "
               "softmax is recovered exactly at default initialization (both proved).",
        summary="A learnable, input-dependent activation replaces the fixed softmax "
                "in Transformer attention, using a gated score matrix and a "
                "context-conditioned bias.",
    ),
]

PROJECTS = [
    dict(
        slug="proj-transformer", name="Transformer from Scratch", kind="Deep learning fundamentals",
        desc="English to French translation with an encoder-decoder Transformer: "
             "self-attention, sinusoidal positions, causal and padding masks, "
             "teacher forcing and greedy decoding.",
        tech="PyTorch, Hugging Face Datasets",
        metric="Every component written by hand, from attention to decoding.",
    ),
    dict(
        slug="proj-artificial-life", name="Artificial Life", kind="Evolution simulation",
        desc="Multi-species ecosystem of herbivores, carnivores, omnivores and "
             "scavengers, each steered by a neural brain that mutates between generations.",
        tech="Python, NumPy, Matplotlib, pytest",
        metric="Population accounting verified on 3 seeds; stable predator coexistence is still open.",
    ),
    dict(
        slug="proj-cognifyai", name="CognifyAI", kind="Code analysis platform",
        desc="Submitted code passes through a six-stage pipeline: syntax, bugs, "
             "security, complexity, optimization and docstrings.",
        tech="FastAPI, React, TypeScript, PostgreSQL, LangChain",
        metric="Runs fully locally in deterministic mode; LLM enrichment is optional.",
    ),
    dict(
        slug="proj-resume-screening", name="AI Resume Screening Platform", kind="Full-stack product",
        desc="Resumes are parsed, embedded with sentence-transformers and ranked "
             "by background Celery workers behind a Django REST API.",
        tech="Django REST Framework, Celery, Redis, React, Docker",
        metric="Role-based access for candidates and employers, with CSV export.",
    ),
    dict(
        slug="proj-movie-recommender", name="Movie Recommender", kind="Semantic retrieval",
        desc="A Siamese transformer trained with cosine contrastive loss, with "
             "embeddings indexed in FAISS for fast top-K search behind FastAPI.",
        tech="PyTorch, Transformers, FAISS, FastAPI, Docker",
        metric="Treats recommendation as metric learning, not classification.",
    ),
    dict(
        slug="proj-har", name="Human Activity Recognition", kind="Time-series deep learning",
        desc="A hybrid CNN and bidirectional LSTM on raw accelerometer and gyroscope "
             "signals from the UCI HAR dataset, with experiments tracked in MLflow.",
        tech="PyTorch, MLflow",
        metric="Validation split by subject ID, so overlapping windows never leak.",
    ),
    dict(
        slug="proj-pneumonia", name="Pneumonia Detection", kind="Medical imaging",
        desc="Chest X-ray classifier built with transfer learning, with Grad-CAM "
             "heatmaps that show which regions drive each prediction.",
        tech="PyTorch, Grad-CAM",
        metric="Heatmaps make every prediction inspectable.",
    ),
    dict(
        slug="proj-layaflow", name="LayaFlow", kind="Workflow engine",
        desc="Decision and workflow engine with DAG execution, async task queues, "
             "audit trails and automated escalation.",
        tech="FastAPI, SQLAlchemy, Celery, PostgreSQL, Docker",
        metric="An audit trail on every decision.",
    ),
]

STACK = [
    ("Modeling", ["PyTorch", "TensorFlow", "Hugging Face Transformers", "scikit-learn", "XGBoost"]),
    ("Inference and compression", ["llama.cpp", "GGUF", "QLoRA", "bitsandbytes", "ONNX Runtime", "TorchScript"]),
    ("Retrieval and LLM tooling", ["LangChain", "ChromaDB", "FAISS", "Ollama", "Sentence-Transformers", "Tree-sitter"]),
    ("Backend and serving", ["FastAPI", "Django REST Framework", "Celery", "Redis", "PostgreSQL", "Docker"]),
    ("Interfaces and hardware", ["React", "TypeScript", "Streamlit", "Arduino", "ESP32"]),
]


# ----------------------------------------------------------------------------
# Header
# ----------------------------------------------------------------------------
def header(t):
    W, H = 830, 250
    px0, py0, pw, ph = 470, 48, 330, 140
    cycle = 4.0 * len(TYPED)
    cw = 10.2  # monospace advance at 17px
    parts = []

    parts.append(
        f'<text x="36" y="92" font-family="{SERIF}" font-size="44" font-weight="600" '
        f'fill="{t["ink"]}">{e(NAME)}</text>'
    )
    parts.append(
        f'<text x="38" y="122" font-family="{SANS}" font-size="15" '
        f'fill="{t["muted"]}">{e(HANDLE)}</text>'
    )
    parts.append(f'<path d="M36 142H430" stroke="{t["rule"]}" stroke-width="1"/>')

    # Typed lines: a clip rectangle reveals one character at a time.
    for i, line in enumerate(TYPED):
        n = len(line)
        start = i * 4.0
        dt = 0.045
        pts = [(0.0, 0.0)]
        if start > 0:
            pts.append((start, 0.0))
        for k in range(1, n + 1):
            pts.append((start + k * dt, k * cw))
        pts.append((start + 3.5, 0.0))
        pts.append((cycle, 0.0))
        # collapse duplicate keyTimes, keep the last value for each time
        merged = {}
        for tm, v in pts:
            merged[round(tm / cycle, 5)] = v
        keys = sorted(merged)
        kt = ";".join(f"{k:g}" for k in keys)
        wv = ";".join(f"{merged[k]:.1f}" for k in keys)
        xv = ";".join(f"{36 + merged[k]:.1f}" for k in keys)
        full = n * cw + 4
        parts.append(
            f'<clipPath id="c{i}"><rect x="36" y="166" height="28" width="{full:.0f}">'
            f'<animate attributeName="width" dur="{cycle:g}s" repeatCount="indefinite" '
            f'calcMode="discrete" keyTimes="{kt}" values="{wv}"/></rect></clipPath>'
        )
        parts.append(
            f'<text x="36" y="188" font-family="{MONO}" font-size="17" fill="{t["hi"]}" '
            f'clip-path="url(#c{i})">{e(line)}</text>'
        )
        # cursor follows the reveal and is visible only in this line's window
        on = [0.0, start / cycle, (start + 3.5) / cycle, 1.0]
        ov = ["0", "1", "0", "0"]
        if start == 0:
            on, ov = [0.0, 3.5 / cycle, 1.0], ["1", "0", "0"]
        parts.append(
            f'<rect x="36" y="171" width="8" height="19" fill="{t["hi"]}" opacity="0">'
            f'<animate attributeName="x" dur="{cycle:g}s" repeatCount="indefinite" '
            f'calcMode="discrete" keyTimes="{kt}" values="{xv}"/>'
            f'<animate attributeName="opacity" dur="{cycle:g}s" repeatCount="indefinite" '
            f'calcMode="discrete" keyTimes="{";".join(f"{x:g}" for x in on)}" '
            f'values="{";".join(ov)}"/></rect>'
        )

    # Figure 1: training curves drawn once on load.
    parts.append(
        f'<path d="M{px0} {py0}V{py0 + ph}H{px0 + pw}" fill="none" '
        f'stroke="{t["muted"]}" stroke-width="1.2"/>'
    )
    for k in range(1, 4):
        y = py0 + ph - ph * k / 4
        parts.append(
            f'<path d="M{px0 - 4} {y:.1f}H{px0}" stroke="{t["muted"]}" stroke-width="1"/>'
            f'<path d="M{px0} {y:.1f}H{px0 + pw}" stroke="{t["rule"]}" stroke-width="1" '
            f'stroke-dasharray="2 4"/>'
        )
    for k in range(1, 5):
        x = px0 + pw * k / 4
        parts.append(
            f'<path d="M{x:.1f} {py0 + ph}v4" stroke="{t["muted"]}" stroke-width="1"/>'
        )

    def curve(f):
        n = 80
        pts = []
        for i in range(n):
            s = i / (n - 1)
            pts.append((px0 + pw * s, py0 + ph - ph * 0.95 * f(s)))
        return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)

    train = lambda s: 0.08 + 0.92 * math.exp(-5.2 * s) + 0.012 * math.sin(37 * s) * math.exp(-2 * s)
    val = lambda s: 0.2 + 0.8 * math.exp(-4.4 * s) + 0.02 * math.sin(23 * s + 1) * (1 - 0.5 * s)
    draw = (
        '<animate attributeName="stroke-dasharray" dur="4.5s" fill="freeze" '
        'keyTimes="0;0.08;1" values="0 1;0 1;1 0"/>'
    )
    parts.append(
        f'<path d="{curve(val)}" pathLength="1" fill="none" stroke="{t["muted"]}" '
        f'stroke-width="1.6" stroke-linejoin="round">{draw}</path>'
    )
    parts.append(
        f'<path d="{curve(train)}" pathLength="1" fill="none" stroke="{t["hi"]}" '
        f'stroke-width="2.2" stroke-linejoin="round">{draw}</path>'
    )

    parts.append(
        f'<text x="{px0 + pw}" y="{py0 + 18}" text-anchor="end" font-family="{SERIF}" '
        f'font-style="italic" font-size="16" fill="{t["ink"]}">'
        f'{rich(["\u03b8 \u2190 \u03b8 \u2212 \u03b7 \u2207L(\u03b8)"])}</text>'
    )
    lx = px0 + pw - 120
    parts.append(
        f'<path d="M{lx} {py0 + 42}h22" stroke="{t["hi"]}" stroke-width="2.2"/>'
        f'<text x="{lx + 28}" y="{py0 + 46}" font-family="{SERIF}" font-style="italic" '
        f'font-size="13" fill="{t["muted"]}">train</text>'
        f'<path d="M{lx} {py0 + 62}h22" stroke="{t["muted"]}" stroke-width="1.6"/>'
        f'<text x="{lx + 28}" y="{py0 + 66}" font-family="{SERIF}" font-style="italic" '
        f'font-size="13" fill="{t["muted"]}">validation</text>'
    )
    parts.append(
        f'<text x="{px0 - 12}" y="{py0 + ph / 2:.0f}" text-anchor="middle" '
        f'transform="rotate(-90 {px0 - 12} {py0 + ph / 2:.0f})" font-family="{SERIF}" '
        f'font-style="italic" font-size="13" fill="{t["muted"]}">loss</text>'
    )
    parts.append(
        f'<text x="{px0 + pw / 2:.0f}" y="{py0 + ph + 22}" text-anchor="middle" '
        f'font-family="{SERIF}" font-style="italic" font-size="13" '
        f'fill="{t["muted"]}">step</text>'
    )
    parts.append(
        f'<text x="{px0}" y="238" font-family="{SERIF}" font-size="12" '
        f'fill="{t["muted"]}">Fig. 1  Training loss against step.</text>'
    )
    return frame(
        W, H, "\n".join(parts), t,
        f"{NAME}, {HANDLE}",
        "Profile header with a typed introduction and an animated training-loss figure.",
        grid=True,
    )


# ----------------------------------------------------------------------------
# Paper cards
# ----------------------------------------------------------------------------
def paper_card(t, idx, p):
    W, pad, tx = 830, 28, 66
    tl = wrap(p["title"], 64)
    rl = wrap(p["result"], 96)
    sl = wrap(p["summary"], 104)
    y = 44
    out = [
        f'<text x="{pad}" y="{y}" font-family="{SERIF}" font-size="19" '
        f'fill="{t["muted"]}">[{idx}]</text>'
    ]
    for line in tl:
        out.append(
            f'<text x="{tx}" y="{y}" font-family="{SERIF}" font-size="20" '
            f'font-weight="600" fill="{t["ink"]}">{e(line)}</text>'
        )
        y += 27
    y -= 27
    y += 24
    out.append(
        f'<text x="{tx}" y="{y}" font-family="{SANS}" font-size="13" '
        f'fill="{t["muted"]}">{e(p["venue"])}</text>'
    )
    y += 18
    out.append(f'<path d="M{tx} {y}H{W - pad}" stroke="{t["rule"]}" stroke-width="1"/>')
    y += 34
    out.append(
        f'<text x="{tx}" y="{y}" font-family="{SERIF}" font-style="italic" '
        f'font-size="20" fill="{t["accent"]}">{rich(p["eq"])}</text>'
    )
    y += 28
    for line in rl:
        out.append(
            f'<text x="{tx}" y="{y}" font-family="{SANS}" font-size="14" '
            f'font-weight="600" fill="{t["ink"]}">{e(line)}</text>'
        )
        y += 21
    y += 2
    for line in sl:
        out.append(
            f'<text x="{tx}" y="{y}" font-family="{SANS}" font-size="13" '
            f'fill="{t["muted"]}">{e(line)}</text>'
        )
        y += 20
    H = y + 14
    return frame(W, H, "\n".join(out), t, p["title"], p["summary"])


# ----------------------------------------------------------------------------
# Project cards (fixed height so the grid lines up)
# ----------------------------------------------------------------------------
def project_layout(p):
    return dict(
        name=wrap(p["name"], 30),
        desc=wrap(p["desc"], 52),
        tech=wrap(p["tech"], 54),
        metric=wrap(p["metric"], 50),
    )


def project_height(p):
    L = project_layout(p)
    return 30 + 24 * len(L["name"]) + 20 + 19 * len(L["desc"]) + 12 \
        + 17 * len(L["tech"]) + 12 + 19 * len(L["metric"]) + 20


def project_card(t, p, H):
    W, pad = 405, 24
    L = project_layout(p)
    y = 36
    out = []
    for line in L["name"]:
        out.append(
            f'<text x="{pad}" y="{y}" font-family="{SERIF}" font-size="19" '
            f'font-weight="600" fill="{t["ink"]}">{e(line)}</text>'
        )
        y += 24
    y -= 24
    y += 20
    out.append(
        f'<text x="{pad}" y="{y}" font-family="{SANS}" font-size="12" '
        f'fill="{t["muted"]}">{e(p["kind"])}</text>'
    )
    y += 10
    out.append(f'<path d="M{pad} {y}H{W - pad}" stroke="{t["rule"]}" stroke-width="1"/>')
    y += 22
    for line in L["desc"]:
        out.append(
            f'<text x="{pad}" y="{y}" font-family="{SANS}" font-size="13" '
            f'fill="{t["ink"]}">{e(line)}</text>'
        )
        y += 19
    y += 6
    for line in L["tech"]:
        out.append(
            f'<text x="{pad}" y="{y}" font-family="{SANS}" font-size="12" '
            f'fill="{t["accent"]}">{e(line)}</text>'
        )
        y += 17
    # metric pinned to the bottom of the card
    mlines = L["metric"]
    my = H - 16 - 19 * (len(mlines) - 1)
    for line in mlines:
        out.append(
            f'<text x="{pad}" y="{my}" font-family="{SERIF}" font-style="italic" '
            f'font-size="14" fill="{t["hi"]}">{e(line)}</text>'
        )
        my += 19
    return frame(W, H, "\n".join(out), t, p["name"], p["desc"])


# ----------------------------------------------------------------------------
# Stack table
# ----------------------------------------------------------------------------
def stack(t):
    W, label_w, x0 = 830, 190, 222
    right = W - 28
    gap, ch, cpad = 8, 26, 12
    y = 30
    out = []
    for label, items in STACK:
        x, row_y = x0, y
        out.append(
            f'<text x="28" y="{row_y + 18}" font-family="{SERIF}" font-style="italic" '
            f'font-size="14" fill="{t["muted"]}">{e(label)}</text>'
        )
        for it in items:
            w = round(len(it) * 6.9 + 2 * cpad)
            if x + w > right:
                x, row_y = x0, row_y + ch + gap
            out.append(
                f'<rect x="{x}" y="{row_y}" width="{w}" height="{ch}" rx="3" '
                f'fill="none" stroke="{t["rule"]}"/>'
                f'<text x="{x + w / 2:.0f}" y="{row_y + 17}" text-anchor="middle" '
                f'font-family="{SANS}" font-size="13" fill="{t["ink"]}">{e(it)}</text>'
            )
            x += w + gap
        y = row_y + ch + 18
        out.append(f'<path d="M28 {y - 9}H{right}" stroke="{t["grid"]}" stroke-width="1"/>')
    H = y + 6
    return frame(W, H, "\n".join(out), t, "Technical stack",
                 "Tools grouped by role: modeling, inference, retrieval, serving, interfaces.")


# ----------------------------------------------------------------------------
def main():
    ph = max(project_height(p) for p in PROJECTS)
    for name, t in THEMES.items():
        write(OUT / f"header-{name}.svg", header(t))
        write(OUT / f"stack-{name}.svg", stack(t))
        for i, p in enumerate(PAPERS, 1):
            write(OUT / f"{p['slug']}-{name}.svg", paper_card(t, i, p))
        for p in PROJECTS:
            write(OUT / f"{p['slug']}-{name}.svg", project_card(t, p, ph))
    print("project card height:", ph)


if __name__ == "__main__":
    main()
