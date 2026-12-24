"""Make the tables and the figure from v2/results/results.json. Numbers are rounded here, once.

Usage (from the repository root): python -I v2/report.py
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402

INK, MUTED, RULE = "#222222", "#8a8a8a", "#bdbdbd"


def n(x) -> str:
    return f"{x:,}"


def p(x) -> str:
    return "<0.001" if x < 0.001 else f"{x:.3f}"


def rr(c) -> str:
    return f"{c['rr']:.3f} ({c['lo']:.3f}-{c['hi']:.3f})"


def table(header: list, rows: list) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(v) for v in r) + " |" for r in rows]
    return "\n".join(out) + "\n"


def table1(r) -> str:
    """Nights, accidents and station-nights by full-moon status (STROBE 14a)."""
    d, m, g = r["describe"], r["main"], r["cloud"]["groups"]
    nights, fm_nights = d["nights"], d["full_moon_nights"]
    events, fm_events = d["events"], m["full_moon_events"]

    def three(total, fm):
        return [n(total), n(fm), n(total - fm)]

    rows = [
        ["Nights"] + three(nights, fm_nights),
        ["Night-time injury accidents"] + three(events, fm_events),
        ["Accidents per night, mean", f"{events / nights:.1f}", f"{d['mean_per_night_full_moon']:.1f}",
         f"{d['mean_per_night_other']:.1f}"],
    ]
    for key, label in (("clear_le7", "cloud <=7 tenths"), ("cloudy_gt7", "cloud >7 tenths")):
        x = g[key]
        rows.append([f"Station-nights analysed, {label}"] + three(x["rows"], x["full_moon_rows"]))
        rows.append([f"Accidents in station-nights, {label}"] + three(x["events"], x["full_moon_events"]))
    return table(["", "All nights", "Full-moon nights", "Other nights"], rows)


def table3() -> str:
    """The words and weights that turn a night weather summary into tenths of cloud (config.py)."""
    names = {"快晴": "Clear", "薄曇": "Thin cloud", "晴": "Fine", "曇": "Cloudy", "後一時": "Then briefly", "後時々": "Then at times",
             "後": "Then", "一時": "Briefly", "時々": "At times"}
    rows = [[f"{names[w]} ({w})", f"{v:.1f} tenths"] for w, v in C.CLOUD_BASE]
    rows.append(["Rain, snow, sleet, drizzle, fog or thunder", f"{C.CLOUD_PRECIP_VALUE:.1f} tenths"])
    rows += [[f"{names[w]} ({w})", f"weights {a:.1f} before, {b:.1f} after"] for w, a, b in C.CLOUD_SEPARATORS]
    return table(["Word in the summary", "Value or weights"], rows)


def table4() -> str:
    """What changed from the first version and from the plan, and when."""
    before = "Before"
    return table(["Item", "First version or plan", "This version", "When and why"], [
        ["Time and place of the full moon", "Text: prefectural centroid, no time. Code: time and place of each accident, with the first record of a date deciding",
         "21:00, seen from the centre of the Earth", before + ". The value of a night had depended on the order of the records"],
        ["Age of the moon", "Code: 13 to 16 days required, not stated", "No condition", before],
        ["Cloud cover", "One national value per night", "Nearest station of each accident", before],
        ["Reading of the weather summaries", "Split once, with \"briefly\" and \"at times\" before \"then\"", "Split at every joining word, in the order of Table 3", before],
        ["Accidents reported late for December 2024", "Missed", "Counted", before],
        ["Dawn accidents", "Counted as dark-night accidents", "Not counted", before],
        ["Negative binomial model", "Planned: standard fit", "Fitted by profile likelihood", "After. The first fit did not converge"],
        ["Standard errors", "First version: overdispersion ignored. Plan: scaled by the Pearson dispersion", "Clustered by lunar cycle", "Scaling before; clustering after, on review of a draft"],
        ["Standard errors clustered by night", "None", "Added for comparison", "After. Review of a draft"],
        ["Police-weather model", "First version: described as planned, not run. Plan: none", "Added", "After. Review of a draft"],
    ])


def table2(r) -> str:
    """Every conditional Poisson estimate with its P under the three ways of estimating standard errors: clustered by
    lunar cycle (used for the intervals), the planned Pearson-scaled ones, and clustered by night."""
    s = r["sensitivity"]
    covid = "-".join(str(y) for y in C.COVID_YEARS)
    cloud = (("clear_le7", "Cloud <=7 tenths"), ("cloudy_gt7", "Cloud >7 tenths"),
             ("ratio_cloudy_to_clear", "Ratio >7 vs <=7"))
    police = (("clear", "Fine"), ("other", "Other"), ("ratio_other_to_clear", "Ratio other vs fine"))
    blocks = [
        ("Main", r["main"], (("full_moon", "All nights"),)),
        ("Cloud", r["cloud"], cloud),
        ("Police weather at the scene", r["police_weather"], police),
        (f"Main, without {covid}", s["main_without_covid_years"], (("full_moon", "All nights"),)),
        (f"Cloud, without {covid}", s["cloud_without_covid_years"], cloud),
        (f"Cloud, within {C.NEAR_KM:.0f} km of the station", s["cloud_within_near_km"], cloud),
    ]
    rows = []
    for analysis, fit, estimates in blocks:
        for key, label in estimates:
            night = fit.get("night_clustered_se")
            rows.append([analysis, label, rr(fit[key]), p(fit[key]["p"]), p(fit["planned_se"][key]["p"]),
                         p(night[key]["p"]) if night else "n/a"])
    return table(["Analysis", "Estimate", "Rate ratio (95% CI)", "P, by cycle", "P, Pearson", "P, by night"], rows)


def figure1(r, path: Path) -> None:
    s = r["sensitivity"]
    rows = [
        ("All nights", r["main"]["full_moon"], INK),
        ("Cloud <=7 tenths", r["cloud"]["clear_le7"], INK),
        ("Cloud <=7, without 2020-2021", s["cloud_without_covid_years"]["clear_le7"], MUTED),
        (f"Cloud <=7, within {C.NEAR_KM:.0f} km", s["cloud_within_near_km"]["clear_le7"], MUTED),
        ("Cloud >7 tenths", r["cloud"]["cloudy_gt7"], INK),
        ("Cloud >7, without 2020-2021", s["cloud_without_covid_years"]["cloudy_gt7"], MUTED),
        (f"Cloud >7, within {C.NEAR_KM:.0f} km", s["cloud_within_near_km"]["cloudy_gt7"], MUTED),
    ]
    fig, ax = plt.subplots(figsize=(6.0, 3.4), dpi=200)
    for i, (label, c, color) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.plot([c["lo"], c["hi"]], [y, y], color=color, lw=2, solid_capstyle="round")
        ax.plot(c["rr"], y, "o", color=color, ms=6, mec="white", mew=1.5)
    ax.axvline(1.0, color=RULE, lw=1, zorder=0)
    ax.set_yticks(range(len(rows)), [lab for lab, _, _ in reversed(rows)], fontsize=8)
    ax.set_xlabel("Rate ratio, full-moon nights vs other nights (95% CI)", fontsize=8)
    ax.tick_params(axis="x", labelsize=8)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def main() -> None:
    r = json.loads((C.RESULTS / "results.json").read_text())
    (C.RESULTS / "table1.md").write_text(table1(r))
    (C.RESULTS / "table2.md").write_text(table2(r))
    (C.RESULTS / "table3.md").write_text(table3())
    (C.RESULTS / "table4.md").write_text(table4())
    figure1(r, C.RESULTS / "figure1.png")
    print("wrote table1.md table2.md table3.md table4.md figure1.png in", C.RESULTS)


if __name__ == "__main__":
    main()
