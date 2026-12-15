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


def table2(r) -> str:
    m, c = r["main"], r["cloud"]
    g = c["groups"]
    rows = [
        ["All nights", "Night", n(m["events"]), n(m["full_moon_rows"]), rr(m["full_moon"]), p(m["full_moon"]["p"])],
        ["Cloud <=7 tenths at the nearest station", "Station-night", n(g["clear_le7"]["events"]),
         n(g["clear_le7"]["full_moon_rows"]), rr(c["clear_le7"]), p(c["clear_le7"]["p"])],
        ["Cloud >7 tenths at the nearest station", "Station-night", n(g["cloudy_gt7"]["events"]),
         n(g["cloudy_gt7"]["full_moon_rows"]), rr(c["cloudy_gt7"]), p(c["cloudy_gt7"]["p"])],
        ["Ratio of the two rate ratios (>7 vs <=7)", "", "", "", rr(c["ratio_cloudy_to_clear"]),
         p(c["ratio_cloudy_to_clear"]["p"])],
    ]
    return table(["Analysis", "Unit", "Accidents", "Full-moon units", "Rate ratio (95% CI)", "P"], rows)


def table3(r) -> str:
    s = r["sensitivity"]
    cv, near, nb = s["cloud_without_covid_years"], s["cloud_within_near_km"], s["main_negative_binomial"]
    mc = s["main_without_covid_years"]["full_moon"]
    pw = r["police_weather"]
    covid = "-".join(str(y) for y in C.COVID_YEARS)
    km = f"{C.NEAR_KM:.0f}"
    rows = [
        [f"Without {covid}", "All nights", rr(mc), p(mc["p"])],
        [f"Without {covid}", "Cloud <=7", rr(cv["clear_le7"]), p(cv["clear_le7"]["p"])],
        [f"Without {covid}", "Cloud >7", rr(cv["cloudy_gt7"]), p(cv["cloudy_gt7"]["p"])],
        [f"Without {covid}", "Ratio >7 vs <=7", rr(cv["ratio_cloudy_to_clear"]), p(cv["ratio_cloudy_to_clear"]["p"])],
        ["Negative binomial", "All nights", rr(nb), p(nb["p"])],
        [f"Within {km} km of the station", "Cloud <=7", rr(near["clear_le7"]), p(near["clear_le7"]["p"])],
        [f"Within {km} km of the station", "Cloud >7", rr(near["cloudy_gt7"]), p(near["cloudy_gt7"]["p"])],
        [f"Within {km} km of the station", "Ratio >7 vs <=7", rr(near["ratio_cloudy_to_clear"]),
         p(near["ratio_cloudy_to_clear"]["p"])],
        ["Police weather at the scene", "Clear", rr(pw["clear"]), p(pw["clear"]["p"])],
        ["Police weather at the scene", "Other", rr(pw["other"]), p(pw["other"]["p"])],
        ["Police weather at the scene", "Ratio other vs clear", rr(pw["ratio_other_to_clear"]),
         p(pw["ratio_other_to_clear"]["p"])],
    ]
    return table(["Analysis", "Estimate", "Rate ratio (95% CI)", "P"], rows)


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
    (C.RESULTS / "table3.md").write_text(table3(r))
    figure1(r, C.RESULTS / "figure1.png")
    print("wrote table1.md table2.md table3.md figure1.png in", C.RESULTS)


if __name__ == "__main__":
    main()
