"""The eight charts of lexington-tyson-plant-closure, redrawn in the new site design (December 28, 2026).

Follows ~/.claude/d4tp-process/CHARTS.md, "Rebuilding an older chart": only the look changes.
Every number is read from data/processed and data/manual, the same files charts.py reads.
Colors: Dawson County blue and Lexington light orange in every chart that has them.

    .venv/bin/python scripts/charts_v2.py [name ...]      (from the repo root)
"""
import csv
import datetime as dt
import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

sys.path.insert(0, os.path.expanduser("~/.claude/d4tp-process"))
import d4tp_chart_style as d4  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "posts" / "lexington-tyson-plant-closure" / "images" / "v2"
METHOD = "https://github.com/Data4ThePeople/DawsonCounty/blob/main/DATASETS.md"
AP = "Jan. Feb. March April May June July Aug. Sept. Oct. Nov. Dec.".split()
CLOSED = dt.date(2026, 1, 20)
BOLD = {"fontweight": "semibold"}
DASH = (0, (4, 2))
d4.use()


def read(name, folder="processed"):
    with open(ROOT / "data" / folder / name, newline="") as f:
        return list(csv.DictReader(f))


def day(r):
    return dt.date(int(r["year"]), int(r["month"]), 1)


def num(s):
    return float(s) if s != "" else float("nan")


def finish(fig, stem, rows, **meta):
    d4.save(fig, OUT / f"{stem}.png")
    plt.close(fig)
    with open(OUT / f"{stem}.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["date", "value", "series"])
        w.writerows(r for r in rows if r[1] == r[1])
    d4.write_meta(OUT / stem, method_link=METHOD, **meta)


def note(ax, text, xy, dx=0, dy=0, color=d4.TEXT, size=d4.NOTE_PT, ha="center", va="center", back=False, **kw):
    return ax.annotate(text, xy, xytext=(dx, dy), textcoords="offset points", color=color, fontsize=size, ha=ha, va=va,
                       linespacing=1.2, zorder=6,
                       bbox=dict(facecolor=d4.BG, edgecolor="none", pad=1.5) if back else None, **kw)


def event(ax, x):
    ax.axvline(x, color=d4.TEXT_MUTED, lw=1.2, ls=(0, (3, 3)), zorder=1)


def comma(ax):
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))


def percent(ax):
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))


def months(ax, x):
    ax.set_xlim(x[0] - dt.timedelta(days=20), x[-1] + dt.timedelta(days=25))
    t = [d for d in x if d.month in (1, 7)]
    ax.set_xticks(t, [f"{AP[d.month - 1]}\n{d.year}" if d.month == 1 else AP[d.month - 1] for d in t])


def population():
    d = read("decennial_population.csv")
    s = {n: {int(r["year"]): int(r["population"]) for r in d if r["geography"] == g}
         for n, g in (("Dawson County", "Dawson County"), ("Lexington", "Lexington city"))}
    fig, ax = d4.figure()
    for i, (n, v) in enumerate(s.items()):
        ax.plot(list(v), list(v.values()), color=d4.SERIES[i], lw=3.2, marker="o", zorder=4)
        for y, p in v.items():
            low = y == 1990                # the line rises steeply after 1990, so that label goes under the point
            note(ax, f"{p:,}", (y, p), dx=-5 if y in (1970, 1980) else 0, dy=-17 if low else 18 if y == 1970 else 15, color=d4.SERIES_TEXT[i], back=low, **BOLD)
        y0 = min(v)
        note(ax, n, (y0, v[y0]), dx=-8, dy=-24, color=d4.SERIES_TEXT[i], size=d4.LABEL_PT, ha="left", **BOLD)
    event(ax, 1985)
    event(ax, 1990.85)
    note(ax, "1985: combine\nplant closes", (1985, 14600), dx=-6, color=d4.TEXT_MUTED, ha="right", back=True)
    note(ax, "1990: beef\nplant opens", (1990.85, 14600), dx=6, color=d4.TEXT_MUTED, ha="left", back=True)
    ax.set_ylim(0, 28000)
    ax.set_xlim(1936, 2024)
    ax.set_xticks(range(1940, 2021, 10))
    comma(ax)
    finish(fig, "01-population", [(y, p, n) for n, v in s.items() for y, p in v.items()],
           title="Population of Lexington and Dawson County, 1940 to 2020", source="U.S. Census Bureau",
           caption="Residents counted in each census. City counts are shown from 1970.", data_through="2020-04-01",
           cadence="every 10 years",
           alt="Line chart of residents counted in each census. Dawson County had 17,890 residents in 1940, 22,304 in 1980, "
               "19,940 in 1990, 24,365 in 2000 and 24,111 in 2020. Lexington had 5,654 in 1970, 7,040 in 1980, 6,601 in "
               "1990, 10,011 in 2000, 10,230 in 2010 and 10,348 in 2020. Dashed lines mark 1985, when the combine plant "
               "closed, and 1990, when the beef plant opened.")


def hispanic():
    d = [r for r in read("decennial_population.csv") if r["geography"] == "Lexington city" and r["hispanic_or_latino"]]
    pairs = [(int(r["hispanic_or_latino"]), int(r["population"])) for r in d]
    xs = [int(r["year"]) + 0.25 for r in d]             # each census is taken on April 1
    sh = [100 * a / b for a, b in pairs]
    fig, ax = d4.figure()
    opened = 1990 + 10.25 / 12                          # production began November 8, 1990
    event(ax, opened)
    note(ax, "November 1990:\nthe beef plant opens", (opened, 74), dx=8, color=d4.TEXT_MUTED, ha="left")
    ax.plot(xs, sh, color=d4.SERIES[1], lw=3.6, marker="o", ms=9, zorder=4)
    for i, (x, v, (a, b)) in enumerate(zip(xs, sh, pairs)):
        kw = dict(ha="center") if i else dict(ha="right")
        dx = (-10, -32, -24, -14)[i]        # clear of the rising line
        note(ax, f"{v:.0f}%", (x, v), dx=dx, dy=34 if i else 8, color=d4.SERIES_TEXT[1], size=20, fontweight="bold", **kw)
        note(ax, f"{a:,} of {b:,}", (x, v), dx=dx, dy=15 if i else -11, color=d4.TEXT_MUTED, **kw)
    note(ax, "April 1990\ncensus", (xs[0], sh[0]), dx=-10, dy=43, color=d4.TEXT_MUTED, ha="right")
    ax.set_ylim(0, 80)
    ax.set_xlim(1983, 2024)
    ax.set_xticks([1990, 2000, 2010, 2020])
    ax.set_yticks(range(0, 81, 20))
    percent(ax)
    finish(fig, "02-hispanic-share", [(r["year"], round(v, 2), "Hispanic or Latino share of Lexington residents, percent")
                                      for r, v in zip(d, sh)],
           title="Share of Lexington residents who are Hispanic or Latino", source="U.S. Census Bureau",
           caption="Percent of residents who reported Hispanic or Latino origin in each census.", data_through="2020-04-01",
           cadence="every 10 years",
           alt="Line chart of the share of Lexington residents of Hispanic or Latino origin. It was 5% in the April 1990 "
               "census (329 of 6,601), 51% in 2000 (5,121 of 10,011), 60% in 2010 (6,183 of 10,230) and 65% in 2020 "
               "(6,752 of 10,348). A dashed line marks November 1990, when the beef plant opened.")


def before():
    g = {}
    for r in read("acs_2020_2024.csv"):
        g.setdefault(r["geography"], {})[r["variable"]] = float(r["estimate"])
    geos = ["Lexington city", "Dawson County", "Nebraska", "United States"]
    names = ["Lexington", "Dawson County", "Nebraska", "United States"]
    panels = [("Born outside\nthe U.S.", lambda v: 100 * v["B05002_013"] / v["B05002_001"]),
              ("Speak a language\nother than English\nat home", lambda v: 100 - 100 * v["C16001_002"] / v["C16001_001"]),
              ("Workers employed\nin manufacturing", lambda v: 100 * (v["C24030_007"] + v["C24030_034"]) / v["C24030_001"])]
    fig = plt.figure(figsize=(8, 4.5), dpi=d4.DPI)
    rows = []
    for i, (ttl, f) in enumerate(panels):
        ax = fig.add_axes([0.225 + i * 0.262, 0.04, 0.235, 0.68])
        v = [f(g[x]) for x in geos]
        ax.barh(range(4), v, height=0.62, color=[d4.SERIES[1], d4.SERIES[0], d4.CONTEXT, d4.CONTEXT])
        for j, x in enumerate(v):
            note(ax, f"{x:.0f}%", (x, j), dx=5, size=d4.TICK_PT, ha="left", **BOLD)
        ax.set_ylim(3.5, -0.5)
        ax.set_xlim(0, 100)
        ax.set_xticks([])
        ax.set_yticks(range(4), names if i == 0 else [""] * 4)
        ax.tick_params(axis="y", labelcolor=d4.TEXT)
        ax.grid(False)
        ax.spines["bottom"].set_visible(False)
        fig.text(0.225 + i * 0.262, 0.755, ttl, fontsize=d4.NOTE_PT, va="bottom", linespacing=1.2, **BOLD)
        rows += [("2020 to 2024", round(x, 2), f"{n}: {ttl}".replace("\n", " ")) for n, x in zip(names, v)]
    finish(fig, "03-before-the-closure", rows, title="How Lexington compared before the plant closed", width="wide",
           source="U.S. Census Bureau, American Community Survey", data_through="2024-12-31", cadence="5-year survey",
           caption="Percent, survey estimates for 2020 to 2024. Language is for residents age 5 and over; manufacturing is "
                   "for employed residents age 16 and over.",
           alt="Three sets of horizontal bars. Born outside the U.S.: Lexington 42%, Dawson County 23%, Nebraska 8%, United "
               "States 14%. Speak a language other than English at home: Lexington 69%, Dawson County 37%, Nebraska 13%, "
               "United States 22%. Workers employed in manufacturing: Lexington 43%, Dawson County 26%, Nebraska 10%, "
               "United States 10%.")


def tyson():
    d = [(r["fiscal_year"], int(r["operating_income_musd"])) for r in read("tyson_beef_segment.csv", "manual")]
    fig, ax = d4.figure()
    red, blue = 6, 0                                    # dark orange below zero, D4TP blue above
    ax.barh(range(len(d)), [v for _, v in d], height=0.62, color=[d4.SERIES[red if v < 0 else blue] for _, v in d])
    ax.axvline(0, color=d4.TEXT_MUTED, lw=1)
    for i, (_, v) in enumerate(d):
        s = -1 if v < 0 else 1
        note(ax, f"{'−' if v < 0 else ''}${abs(v):,} million", (v, i), dx=6 * s, color=d4.SERIES_TEXT[red if v < 0 else blue],
             size=d4.TICK_PT, ha="right" if v < 0 else "left", **BOLD)
    note(ax, "Loss", (0, -0.85), dx=-8, color=d4.SERIES_TEXT[red], size=d4.LABEL_PT, ha="right", **BOLD)
    note(ax, "Profit", (0, -0.85), dx=8, color=d4.SERIES_TEXT[blue], size=d4.LABEL_PT, ha="left", **BOLD)
    ax.set_yticks(range(len(d)), [y for y, _ in d])
    ax.tick_params(axis="y", labelcolor=d4.TEXT)
    ax.set_ylim(len(d) - 0.5, -1.2)
    ax.set_xlim(-3000, 4900)
    ax.set_xticks([])
    ax.grid(False)
    ax.spines["bottom"].set_visible(False)
    finish(fig, "04-tyson-beef-segment", [(f"fiscal {y}", v, "Beef segment operating income, $ million") for y, v in d],
           title="Tyson’s beef business, profit or loss by fiscal year", data_through="2025-09-27", cadence="yearly",
           source="Tyson Foods earnings releases filed with the SEC",
           caption="Beef segment operating income, millions of dollars. Fiscal years end around September 30. Fiscal 2020 is "
                   "as restated a year later.",
           alt="Horizontal bar chart of Tyson's beef segment operating income by fiscal year: $1,107 million in 2019, $1,580 "
               "million in 2020, $3,240 million in 2021, $2,502 million in 2022, a loss of $91 million in 2023, a loss of "
               "$381 million in 2024 and a loss of $1,135 million in 2025. Losses are drawn as bars to the left.")


def cattle():
    inv = {int(r["year"]): int(r["head"]) / 1e6 for r in read("cattle_inventory_jan1.csv") if int(r["year"]) >= 1950}
    pr = {day(r): float(r["dollars_per_cwt"]) for r in read("steer_heifer_price_received_monthly.csv") if int(r["year"]) >= 2000}
    fig = plt.figure(figsize=(8, 5.4), dpi=d4.DPI)
    a1, a2 = fig.add_axes([0.062, 0.09, 0.395, 0.66]), fig.add_axes([0.57, 0.09, 0.42, 0.66])
    for x, head, sub in ((0.01, "Fewer cattle", "All U.S. cattle and calves,\nJanuary 1, millions"),
                         (0.51, "Costlier cattle", "Price paid to producers for steers\nand heifers, per 100 pounds")):
        fig.text(x, 0.955, head, fontsize=d4.LABEL_PT, va="center", **BOLD)
        fig.text(x, 0.92, sub, fontsize=d4.NOTE_PT, color=d4.TEXT_MUTED, va="top", linespacing=1.2)
    blue, orange = d4.SERIES_TEXT[:2]
    a1.plot(list(inv), list(inv.values()), color=d4.SERIES[0], lw=3, zorder=4)
    peak, last = max(inv, key=inv.get), max(inv)
    for y, dx, dy, ha in ((peak, 0, 15, "center"), (last, 6, -20, "right")):
        a1.plot([y], [inv[y]], "o", color=d4.SERIES[0], zorder=5)
        note(a1, f"{y}: {inv[y]:.1f} million", (y, inv[y]), dx=dx, dy=dy, color=blue, ha=ha, back=True, **BOLD)
    a1.set_ylim(0, 145)
    a1.set_xlim(1946, 2029)
    a1.set_xticks([1950, 1970, 1990, 2010])
    a1.set_yticks(range(0, 141, 20))
    a2.axvspan(dt.date(2023, 10, 1), dt.date(2025, 9, 30), color=d4.GRID, lw=0, zorder=0)
    note(a2, "Tyson fiscal\n2024 and 2025", (dt.date(2024, 10, 1), 22), color=d4.TEXT_MUTED)
    a2.plot(list(pr), list(pr.values()), color=d4.SERIES[1], lw=2.6, zorder=4)
    hi = max(pr, key=pr.get)
    for d, dx, dy, ha, sep in ((dt.date(2020, 1, 1), -14, -52, "center", "\n"), (hi, -20, 8, "right", ": "),
                               (dt.date(2026, 1, 1), 13, -12, "left", "\n")):
        a2.plot([d], [pr[d]], "o", color=d4.SERIES[1], zorder=5)
        note(a2, f"{AP[d.month - 1]} {d.year}{sep}${pr[d]:.0f}", (d, pr[d]), dx=dx, dy=dy, color=orange, ha=ha, **BOLD)
    a2.set_ylim(0, 290)
    a2.set_xlim(dt.date(1998, 1, 1), dt.date(2040, 1, 1))
    a2.set_xticks([dt.date(y, 1, 1) for y in (2000, 2010, 2020)], ["2000", "2010", "2020"])
    a2.set_yticks(range(0, 251, 50))
    a2.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:.0f}"))
    finish(fig, "05-cattle-herd-and-prices", [(f"{y}-01-01", v, "All cattle and calves, millions") for y, v in inv.items()]
           + [(d, v, "Steers and heifers, dollars per 100 pounds") for d, v in pr.items()],
           title="Fewer cattle, costlier cattle", width="wide", source="USDA National Agricultural Statistics Service",
           caption="Cattle counted on January 1 of each year; prices are monthly and not adjusted for inflation.",
           data_through=str(max(pr)), cadence="yearly and monthly",
           alt="Two line charts. Left: all cattle and calves in the U.S. on January 1 peaked at 132.0 million in 1975 and stood "
               "at 86.2 million in 2026. Right: the price paid to producers for steers and heifers was $125 per 100 pounds in "
               "January 2020, $233 in January 2026 and $258 in June 2026. Tyson's fiscal years 2024 and 2025 are shaded.")


def jobs():
    fig, ax = d4.figure()
    a, b = dt.date(2025, 3, 1), dt.date(2026, 3, 1)
    rows = []
    for key, name, c, tc, ls, up in (("all jobs", "All jobs", d4.TEXT_MUTED, d4.TEXT_MUTED, DASH, 24),
                                     ("private jobs", "Private jobs", d4.SERIES[0], d4.SERIES_TEXT[0], "-", 21),
                                     ("private manufacturing", "Manufacturing jobs", d4.SERIES[1], d4.SERIES_TEXT[1], "-", 18)):
        s = {dt.date(int(r["year"]), (int(r["quarter"]) - 1) * 3 + i, 1): int(r[f"month{i}_jobs"])
             for r in read("qcew_dawson_quarterly.csv") if r["series"] == key and r["flag"] == "" for i in (1, 2, 3)}
        x = sorted(s)
        ax.plot(x, [s[d] for d in x], color=c, lw=3, ls=ls, zorder=4)
        note(ax, name, (x[0], s[x[0]]), dy=up, color=tc, size=d4.LABEL_PT, ha="left", **BOLD)
        for d in (a, b):
            ax.plot([d], [s[d]], "o", color=c, zorder=5)
        note(ax, f"{s[a]:,}", (a, s[a]), dx=-2, dy=19, color=tc, ha="right", **BOLD)
        note(ax, f"{s[b]:,}", (b, s[b]), dx=9, color=tc, ha="left", back=True, **BOLD)
        rows += [(d, s[d], name) for d in x]
    ax.set_ylim(0, 13500)
    ax.set_xlim(dt.date(2013, 10, 1), dt.date(2027, 7, 1))
    ax.set_xticks([dt.date(y, 1, 1) for y in range(2014, 2027, 2)], range(2014, 2027, 2))
    ax.set_yticks(range(0, 12001, 2000))
    comma(ax)
    finish(fig, "06-jobs-in-county", rows, title="Jobs located in Dawson County, 2014 to 2026", data_through="2026-03-31",
           source="U.S. Bureau of Labor Statistics, Quarterly Census of Employment and Wages", cadence="monthly",
           caption="Jobs by month, January 2014 to March 2026. Labeled points are March 2025 and March 2026.",
           alt="Line chart of jobs located in Dawson County. All jobs went from 11,868 in March 2025 to 8,121 in March 2026. "
               "Private jobs went from 9,444 to 5,673. Manufacturing jobs went from 3,997 to 677. All three lines are nearly "
               "flat from 2014 through 2025 and then drop sharply.")


def laus():
    rows = [r for r in read("laus_dawson_monthly.csv") if int(r["year"]) >= 2024]
    return rows, [day(r) for r in rows]


def unemployment():
    rows, x = laus()
    co = {d: num(r["unemployment_rate"]) for d, r in zip(x, rows)}
    fig, ax = d4.figure()
    out = [(d, v, "Dawson County") for d, v in co.items()]
    for geo, name, c, ls, dy in (("United States", "U.S.", d4.TEXT_MUTED, DASH, 5), ("Nebraska", "Nebraska", d4.CONTEXT, "-", -5)):
        s = {day(r): num(r["unemployment_rate"]) for r in read("unemployment_rate_compare.csv") if r["geography"] == geo}
        ax.plot(x, [s.get(d, float("nan")) for d in x], color=c, lw=2.4, ls=ls, zorder=3)
        note(ax, f"{name}, {s[x[-1]]:.1f}%", (x[-1], s[x[-1]]), dx=9, dy=dy, color=d4.TEXT_MUTED, ha="left", **BOLD)
        out += [(d, s.get(d, float("nan")), geo) for d in x]
    ax.plot(x, list(co.values()), color=d4.SERIES[0], lw=3.6, zorder=4)
    known = {d: v for d, v in co.items() if v == v}
    peak, last = max(known, key=known.get), max(known)
    for d, dx, dy, ha in ((dt.date(2026, 1, 1), -4, -18, "right"), (dt.date(2026, 2, 1), -13, 0, "right"),
                          (peak, 18, 15, "center"), (last, 10, 0, "left")):
        ax.plot([d], [co[d]], "o", color=d4.SERIES[0], ms=8, zorder=5)
        text = f"Dawson\nCounty,\n{co[d]:.1f}%" if d == last else f"{co[d]:.1f}%"
        note(ax, text, (d, co[d]), dx=dx, dy=dy, color=d4.SERIES_TEXT[0], size=d4.TICK_PT, ha=ha, back=d.month == 2, **BOLD)
    ax.set_ylim(0, 24)
    ax.set_yticks(range(0, 21, 5))
    percent(ax)
    months(ax, x)
    ax.set_xlim(right=x[-1] + dt.timedelta(days=205))
    event(ax, CLOSED)
    note(ax, "Plant closes\nJan. 20, 2026", (CLOSED, 22.3), dx=-6, color=d4.TEXT_MUTED, ha="right")
    finish(fig, "07-unemployment-rate", out, title="Unemployment rate in Dawson County, Nebraska and the U.S.",
           source="U.S. Bureau of Labor Statistics", data_through="2026-08-31", cadence="monthly",
           caption="Percent, monthly, not seasonally adjusted. October 2025 was not published. August 2026 is preliminary.",
           alt="Line chart of monthly unemployment rates. Dawson County's rate tracked Nebraska's near 3% through January 2026, "
               "when it was 3.4%, jumped to 16.9% in February, peaked at 20.1% in March and was 16.4% in August 2026. "
               "Nebraska was 2.8% and the United States 4.3% in August 2026. October 2025 is blank for all three.")


def employed():
    rows, x = laus()
    fig, ax = d4.figure()
    a, b = dt.date(2025, 8, 1), x[-1]
    out = []
    for i, (key, name, up, y) in enumerate((("labor_force", "Labor force", 16, 14620), ("employed", "Employed residents", -17, 12450))):
        s = {d: num(r[key]) for d, r in zip(x, rows)}
        ax.plot(x, list(s.values()), color=d4.SERIES[i], lw=3.4, zorder=4)
        for d in (a, b):
            ax.plot([d], [s[d]], "o", color=d4.SERIES[i], ms=8, zorder=5)
            note(ax, f"{s[d]:,.0f}", (d, s[d]), dx=10 if d == b else 24 * (i == 0), dy=0 if d == b else up,
                 color=d4.SERIES_TEXT[i], size=d4.TICK_PT, ha="left" if d == b else "center", back=d == b, **BOLD)
        note(ax, name, (x[0], y), color=d4.SERIES_TEXT[i], size=d4.LABEL_PT, ha="left", **BOLD)
        out += [(d, v, name) for d, v in s.items()]
    ax.set_ylim(8000, 15500)
    ax.set_yticks(range(8000, 15001, 1000))
    comma(ax)
    months(ax, x)
    ax.set_xlim(right=x[-1] + dt.timedelta(days=115))
    event(ax, CLOSED)
    note(ax, "Plant closes\nJan. 20, 2026", (CLOSED, 15050), dx=-6, color=d4.TEXT_MUTED, ha="right", back=True)
    finish(fig, "08-employed-residents", out, title="Dawson County residents working or looking for work",
           source="U.S. Bureau of Labor Statistics", data_through="2026-08-31", cadence="monthly",
           caption="Residents, monthly, not seasonally adjusted. The axis starts at 8,000. October 2025 was not published.",
           alt="Line chart of Dawson County residents, January 2024 to August 2026. Employed residents fell from 13,292 in "
               "August 2025 to 9,941 in August 2026. The labor force fell from 13,658 to 11,897. Both lines drop sharply "
               "after the plant closed on January 20, 2026. The axis starts at 8,000.")


CHARTSET = {f.__name__: f for f in (population, hispanic, before, tyson, cattle, jobs, unemployment, employed)}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[1:] or CHARTSET:
        CHARTSET[name]()
