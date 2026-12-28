"""Shared local rendering and provenance helpers for the four historical studies."""
from __future__ import annotations

import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "corpus" / "raw"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from methods import serializable

SEED = 2027
BLUE, TEAL, AMBER, TEXT, MUTED, GRID = "#31599A", "#087D74", "#B85F29", "#1C3148", "#53667F", "#DCE4ED"


def source(path):
    return {"path": path.relative_to(ROOT).as_posix(),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def save(directory, inputs, data, fig):
    meta = {"sources": [source(p) for p in inputs],
            "versions": {name:version(name) for name in
                         ["numpy","pandas","scipy","scikit-learn","statsmodels","matplotlib"]}}
    payload = serializable({**meta, **data})
    text = json.dumps(payload, ensure_ascii=False, allow_nan=False, indent=2)
    (directory/"results.json").write_text(text+"\n", encoding="utf-8")
    fig.savefig(directory/"results.png", dpi=170, facecolor="white")
    fig.savefig(directory/"results.svg", facecolor="white", metadata={"Date":None})
    plt.close(fig)
    print(directory.name, "->", directory/"results.json")


def figure(label, title, subtitle, note, widths=(1,1), gap=.34):
    """Two-panel study sheet. Text stays editable in the vector export."""
    plt.rcParams.update({"font.family":"DejaVu Sans", "svg.fonttype":"none",
                         "svg.hashsalt":"mcm-studies", "font.size":10,
                         "axes.labelcolor":MUTED, "axes.titlecolor":TEXT, "text.color":TEXT,
                         "xtick.color":MUTED, "ytick.color":TEXT, "axes.edgecolor":GRID,
                         "xtick.major.size":0, "ytick.major.size":0, "axes.titleweight":"bold",
                         "axes.spines.top":False, "axes.spines.left":False, "axes.spines.right":False})
    fig, axes = plt.subplots(1,2,figsize=(12.8,5.6),gridspec_kw={"width_ratios":widths})
    fig.subplots_adjust(left=.13, right=.97, bottom=.22, top=.68, wspace=gap)
    fig.text(.04,.927,label.upper(), color=TEAL, size=10, weight="bold")
    fig.text(.04,.846,title, size=20, weight="bold")
    fig.text(.04,.785,subtitle, size=11, color=MUTED)
    fig.text(.04,.055,note, size=9, color=MUTED)
    for ax in axes:
        ax.set_axisbelow(True)
        ax.grid(axis="x", color=GRID, lw=.8)
        ax.tick_params(pad=6)
    return fig, axes


def horizontal(ax, labels, values, colors, formatter, xmax=None):
    positions = np.arange(len(values))
    ax.barh(positions, values, color=colors, height=.52)
    ax.set_yticks(positions, labels)
    ax.set_ylim(len(labels)-.45, -.55)
    xmax = xmax if xmax is not None else max(values)*1.26
    ax.set_xlim(0,xmax)
    for i,val in enumerate(values):
        ax.text(val+.02*xmax,i,formatter(val),va="center",size=10,weight="bold")
