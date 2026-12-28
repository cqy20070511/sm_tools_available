"""Rebuild the gallery's 19 input files locally from attributed observations and fixed simulations."""
from __future__ import annotations

import argparse
import hashlib
import json

import numpy as np
import pandas as pd

from ._core import BASE, CHARTS, STYLES, render_chart


def sample_tables():
    original = BASE / "sources" / "gapminder.tsv"
    if hashlib.sha256(original.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != (
        "f74275b4a2f4a7c8e3a09a752f9d6e43d1759d78d5cbfdebaaa3e1a6efc68f78"
    ):
        raise ValueError("The local TSV differs from the archived sample.")
    data = pd.read_csv(original, sep="\t")
    assert len(data) == 1704 and data.country.nunique() == 142 and not data.isna().any().any()
    data["log10_GDPpc"] = np.log10(data.gdpPercap)
    now = data[data.year == 2007].sort_values(["continent", "country"]).copy()
    timeline = data.pivot(index="country", columns="year", values="lifeExp")
    years = data.groupby("year").lifeExp
    continent = now.groupby("continent").lifeExp
    forecast = now[["country", "continent", "lifeExp"]].rename(columns={"lifeExp": "observed"})
    forecast["predicted"] = forecast.country.map(timeline[2002])
    largest = now.nlargest(10, "pop")[["country", "pop"]].copy()
    largest["population_m"] = largest["pop"] / 1e6
    medians = data.groupby(["continent", "year"]).lifeExp.median().reset_index(name="median")
    paired = timeline.loc[largest.country.head(8), [1952, 2007]].reset_index()
    paired.columns.name = None
    yield "line", medians
    yield "band", pd.DataFrame({"median": years.median(), "p10": years.quantile(.1),
                                "p90": years.quantile(.9), "region": "All countries"}).reset_index()
    yield "scatter", now[["country", "continent", "log10_GDPpc", "lifeExp"]]
    yield "bar", largest[["country", "population_m"]]
    yield "interval", pd.DataFrame({"median": continent.median(), "p25": continent.quantile(.25),
                                    "p75": continent.quantile(.75)}).reset_index()
    yield "paired", paired
    yield "box", now[["continent", "country", "lifeExp"]]
    yield "hist", (timeline[2007] - timeline[1952]).reset_index(name="change")
    yield "heatmap", medians[medians.year.isin([1952, 1962, 1972, 1982, 1992, 2002, 2007])]
    yield "hexbin", data[["country", "year", "log10_GDPpc", "lifeExp"]]
    yield "parity", forecast
    yield "residual", forecast
    rng = np.random.default_rng(73)
    records = [(rule, v) for rule, loc, shape in
               (("Nearest", 3.32, .30), ("Pooled", 3.51, .28), ("Fixed zones", 3.72, .36))
               for v in rng.lognormal(loc, shape, 600)]
    yield "ecdf", pd.DataFrame(records, columns=["dispatch", "minutes"])
    prob = rng.uniform(0, 1, 2000)
    yield "calibration", pd.DataFrame({"probability": prob, "late": rng.binomial(1, .08+.73*prob)})
    cost = rng.uniform(300, 1300, 280)
    delay = 5600 / (cost - 125) + 3.4 + rng.gamma(1.8, 2.6, len(cost))
    yield "pareto", pd.DataFrame({"cost": cost, "delay": delay})
    params = {"Distance": 420, "Fuel price": 1.5, "Fuel economy": 8,
              "Labor hours": 28, "Hourly wage": 14, "Lease": 95, "Tolls": 46}

    def total(p):
        return (p["Distance"] * p["Fuel price"] / p["Fuel economy"] + p["Labor hours"] * p["Hourly wage"]
                + p["Lease"] + p["Tolls"])
    base = total(params)
    changes = [[k] + [total({**params, k: v * ratio}) - base for ratio in (.90, 1.10)]
               for k, v in params.items()]
    yield "tornado", pd.DataFrame(changes, columns=["parameter", "low_delta", "high_delta"])
    routes = {
        "North": [(0, 0), (-.6, 1.9), (-2.9, 2.2), (-3.7, 3.1), (-1.1, 4.1), (1.8, 3.7), (2.4, 2.4)],
        "East": [(0, 0), (1.8, .8), (3.9, 1.7), (5.2, .5), (4.6, -1), (2.7, -2.2), (1.1, -1.8)],
        "West": [(0, 0), (-1.7, -.5), (-3.4, .5), (-5.7, -.4), (-5, -2.3), (-3, -2.7), (-1, -2.3)]}
    yield "route", pd.DataFrame([(name, i, x, y) for name, stops in routes.items()
                                 for i, (x, y) in enumerate(stops)],
                                columns=["route", "stop", "east_km", "north_km"])
    pairs = [("Fix data splits", "Fit baseline"), ("Fix data splits", "Fit candidate"),
             ("Fit baseline", "Compare on validation set"), ("Fit candidate", "Compare on validation set"),
             ("Compare on validation set", "Freeze model and thresholds"),
             ("Freeze model and thresholds", "Evaluate once on holdout")]
    yield "flow", pd.DataFrame(pairs, columns=["source", "target"])
    rows = [("Hub A", "North", 120), ("Hub A", "West", 80), ("Hub A", "Central", 30),
            ("Hub B", "West", 70), ("Hub B", "Central", 100), ("Hub B", "South", 30),
            ("Hub C", "Central", 40), ("Hub C", "South", 120)]
    yield "sankey", pd.DataFrame(rows, columns=["origin", "destination", "parcels"])


def sync_catalog():
    # Browsers opened over file:// may prohibit fetch() for JSON.
    obj = json.loads((BASE / "catalog.json").read_text(encoding="utf-8"))
    obj["prompts"] = json.loads((BASE / "prompts.json").read_text(encoding="utf-8"))
    js = "window.MCM_ATLAS=" + json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + ";\n"
    (BASE / "gallery" / "catalog.js").write_text(js, encoding="utf-8")


def build(selected=None, all_styles=False, data_only=False):
    sync_catalog()
    for name, frame in sample_tables():
        if selected and name not in selected:
            continue
        c = CHARTS[name]
        csv_path = BASE.parent / c["sample"]
        csv_path.parent.mkdir(exist_ok=True)
        frame.to_csv(csv_path, index=False, encoding="utf-8-sig", lineterminator="\n", float_format="%.10g")
        if data_only:
            continue
        for s in STYLES if all_styles else [c["example"]]:
            main = s == c["example"]
            print(name, s, flush=True)
            render_chart(csv_path, BASE / "gallery" / s, chart=name, style=s, mapping=c["mapping"],
                         title=c["title"], xlabel=c["xlabel"], ylabel=c["ylabel"], note=c["note"],
                         stem=name, dpi=240 if main else 155,
                         formats=("png", "svg", "pdf") if main else ("png",))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", nargs="+", choices=list(CHARTS))
    parser.add_argument("--all-styles", action="store_true")
    parser.add_argument("--data-only", action="store_true")
    options = parser.parse_args()
    build(options.only, options.all_styles, options.data_only)
