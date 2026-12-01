#!/usr/bin/env python3
"""Generate the static figures embedded in the Phase 15 research report."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from matplotlib.ticker import FuncFormatter


ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "processed"
OUT = Path(__file__).resolve().parent / "figures"
OUT.mkdir(exist_ok=True)

DPP = "#18864B"
KMT = "#356FC1"
ORANGE = "#D97706"
TEAL = "#159A91"
PURPLE = "#7C5CBF"
GRAY = "#6B7280"
GRID = "#D9DEE7"
TEXT = "#172033"
LIGHT = "#F5F7FA"


def set_style():
    font_path = Path(r"C:\Windows\Fonts\msjh.ttc")
    if font_path.exists():
        font_manager.fontManager.addfont(font_path)
        family = font_manager.FontProperties(fname=font_path).get_name()
    else:
        family = "DejaVu Sans"
    plt.rcParams.update(
        {
            "font.family": family,
            "font.size": 11,
            "axes.titlesize": 16,
            "axes.titleweight": "bold",
            "axes.labelcolor": TEXT,
            "axes.edgecolor": GRID,
            "axes.facecolor": "white",
            "figure.facecolor": "white",
            "text.color": TEXT,
            "xtick.color": GRAY,
            "ytick.color": TEXT,
            "legend.frameon": False,
            "axes.unicode_minus": False,
        }
    )


def clean_axis(ax, grid_axis="y"):
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.grid(axis=grid_axis, color=GRID, linewidth=0.8, alpha=0.75)
    ax.set_axisbelow(True)


def save(fig, name):
    fig.savefig(OUT / name, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def signed(value, digits=2, suffix=""):
    return f"{value:+,.{digits}f}{suffix}"


def figure_01_history():
    data = pd.read_csv(PROCESSED / "phase11_historical_standardization.csv")
    years = data["year"].astype(str).tolist()
    dpp = data["G"] / data["E"] * 100
    kmt = data["K"] / data["E"] * 100
    x = np.arange(len(data))
    width = 0.36

    fig, ax = plt.subplots(figsize=(10.5, 6.2))
    bars_d = ax.bar(x - width / 2, dpp, width, color=DPP, label="民進黨候選人／選舉人")
    bars_k = ax.bar(x + width / 2, kmt, width, color=KMT, label="國民黨候選人／選舉人")
    ax.set_title("五屆新北市長選舉：候選人得票占全體選舉人比例", loc="left", pad=14)
    ax.set_ylabel("占選舉人比例（%）")
    ax.set_xticks(x, years)
    ax.set_ylim(0, 42)
    ax.legend(loc="upper center", ncols=2, bbox_to_anchor=(0.5, -0.1))
    clean_axis(ax)
    for bars in (bars_d, bars_k):
        ax.bar_label(bars, fmt="%.1f%%", padding=3, color=TEXT, fontsize=10)
    fig.subplots_adjust(bottom=0.2)
    save(fig, "fig01_mayor_votes_per_electorate.png")


def figure_02_five_districts():
    data = pd.read_csv(PROCESSED / "phase11_district_decomposition.csv").set_index("district")
    districts = ["板橋區", "三重區", "新莊區", "蘆洲區", "五股區"]
    z = data.loc[districts]
    dpp = (z["g26"] / z["E26"] - z["g14"] / z["E14"]) * 100
    kmt = (z["k26"] / z["E26"] - z["k14"] / z["E14"]) * 100
    y = np.arange(len(z))
    height = 0.32

    fig, ax = plt.subplots(figsize=(10.5, 7))
    ax.axvline(0, color=GRAY, linewidth=1.1)
    bd = ax.barh(y - height / 2, dpp, height, color=DPP, label="民進黨")
    bk = ax.barh(y + height / 2, kmt, height, color=KMT, label="國民黨")
    ax.set_title("五個優勢研究區：2014至2026年候選人票／選舉人變化", loc="left", pad=14)
    ax.set_xlabel("變化（百分點，2026－2014）")
    ax.set_yticks(y, [d.replace("區", "") for d in districts])
    ax.invert_yaxis()
    ax.set_xlim(min(-1.8, dpp.min() - 0.5), max(3.5, kmt.max() + 0.7))
    ax.legend(loc="upper right", ncols=2)
    clean_axis(ax, "x")
    for bars in (bd, bk):
        for bar in bars:
            value = bar.get_width()
            ax.text(
                value + (0.08 if value >= 0 else -0.08),
                bar.get_y() + bar.get_height() / 2,
                signed(value, 2, " pp"),
                va="center",
                ha="left" if value >= 0 else "right",
                fontsize=10,
            )
    save(fig, "fig02_five_district_vote_change.png")


def figure_03_age_change():
    data = pd.read_csv(PROCESSED / "phase10_education_election_panel.csv")
    districts = ["板橋區", "三重區", "新莊區", "蘆洲區", "五股區", "新店區", "永和區"]
    rows = []
    for district in districts:
        z = data[data["district"] == district]
        young_14 = z["n20_39_10310"].sum() / z["adult_10310"].sum() * 100
        young_26 = z["n20_39_11510"].sum() / z["adult_11510"].sum() * 100
        old_14 = z["n65_100_10310"].sum() / z["adult_10310"].sum() * 100
        old_26 = z["n65_100_11510"].sum() / z["adult_11510"].sum() * 100
        rows.append((district, young_26 - young_14, old_26 - old_14))
    age = pd.DataFrame(rows, columns=["district", "young", "old"])
    y = np.arange(len(age))
    height = 0.32

    fig, ax = plt.subplots(figsize=(10.5, 7.2))
    ax.axvline(0, color=GRAY, linewidth=1.1)
    by = ax.barh(y - height / 2, age["young"], height, color=ORANGE, label="20–39歲占比")
    bo = ax.barh(y + height / 2, age["old"], height, color=TEAL, label="65歲以上占比")
    ax.set_title("七個研究區的年齡結構變化（2014至2026年）", loc="left", pad=14)
    ax.set_xlabel("占20歲以上人口比例的變化（百分點）")
    ax.set_yticks(y, age["district"].str.replace("區", ""))
    ax.invert_yaxis()
    ax.legend(loc="upper right", ncols=2)
    clean_axis(ax, "x")
    for bars in (by, bo):
        for bar in bars:
            value = bar.get_width()
            ax.text(
                value + (0.08 if value >= 0 else -0.08),
                bar.get_y() + bar.get_height() / 2,
                signed(value, 1, " pp"),
                va="center",
                ha="left" if value >= 0 else "right",
                fontsize=9.5,
            )
    save(fig, "fig03_age_structure_change.png")


def figure_04_scatter():
    data = pd.read_csv(PROCESSED / "phase10_education_election_panel.csv")
    data = data[data["analysis10"] == True].copy()  # noqa: E712
    districts = ["板橋區", "三重區", "新莊區", "蘆洲區", "五股區", "新店區", "永和區"]
    fig, axes = plt.subplots(2, 4, figsize=(14, 8.4), sharex=False, sharey=True)
    axes = axes.ravel()
    for ax, district in zip(axes, districts):
        z = data[data["district"] == district].dropna(subset=["mig_pre24", "white24"])
        x = z["mig_pre24"].to_numpy()
        y = z["white24"].to_numpy()
        r = np.corrcoef(x, y)[0, 1]
        ax.scatter(x, y, s=19, color=PURPLE, alpha=0.62, edgecolors="none")
        if len(z) > 1 and np.ptp(x) > 0:
            slope, intercept = np.polyfit(x, y, 1)
            line_x = np.linspace(x.min(), x.max(), 100)
            ax.plot(line_x, slope * line_x + intercept, color=ORANGE, linewidth=2)
        ax.set_title(f"{district.replace('區', '')}  r={r:.3f}", fontsize=12, loc="left")
        ax.grid(color=GRID, linewidth=0.7, alpha=0.65)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
    axes[-1].axis("off")
    axes[-1].text(
        0.05,
        0.78,
        "圖例\n\n每一點：一個里\n橘線：區內線性趨勢\nr：未控制其他變數的相關係數",
        transform=axes[-1].transAxes,
        va="top",
        fontsize=12,
        color=TEXT,
        linespacing=1.6,
    )
    fig.suptitle("里級臺北淨移入強度與2024民眾黨政黨票", x=0.07, ha="left", fontsize=16, fontweight="bold")
    fig.supxlabel("截至2023年底的臺北淨移入強度（占基期選舉人，百分點）")
    fig.supylabel("2024民眾黨政黨票率（%）")
    fig.tight_layout(rect=[0.02, 0.04, 1, 0.94])
    save(fig, "fig04_migration_tpp_scatter.png")


def figure_07_kmt_scatter():
    data = pd.read_csv(PROCESSED / "phase10_education_election_panel.csv")
    data = data[data["analysis10"] == True].copy()  # noqa: E712
    data["kmt24"] = data["pk24"] / data["pv24"] * 100
    districts = ["板橋區", "三重區", "新莊區", "蘆洲區", "五股區", "新店區", "永和區"]
    fig, axes = plt.subplots(2, 4, figsize=(14, 8.4), sharex=False, sharey=True)
    axes = axes.ravel()
    for ax, district in zip(axes, districts):
        z = data[data["district"] == district].dropna(subset=["mig_pre24", "kmt24"])
        x = z["mig_pre24"].to_numpy()
        y = z["kmt24"].to_numpy()
        r = np.corrcoef(x, y)[0, 1]
        ax.scatter(x, y, s=19, color=KMT, alpha=0.62, edgecolors="none")
        if len(z) > 1 and np.ptp(x) > 0:
            slope, intercept = np.polyfit(x, y, 1)
            line_x = np.linspace(x.min(), x.max(), 100)
            ax.plot(line_x, slope * line_x + intercept, color=ORANGE, linewidth=2)
        ax.set_title(f"{district.replace('區', '')}  r={r:.3f}", fontsize=12, loc="left")
        ax.grid(color=GRID, linewidth=0.7, alpha=0.65)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
    axes[-1].axis("off")
    axes[-1].text(
        0.05,
        0.78,
        "圖例\n\n每一點：一個里\n橘線：區內線性趨勢\nr：未控制其他變數的相關係數",
        transform=axes[-1].transAxes,
        va="top",
        fontsize=12,
        color=TEXT,
        linespacing=1.6,
    )
    fig.suptitle("里級臺北淨移入強度與2024國民黨政黨票", x=0.07, ha="left", fontsize=16, fontweight="bold")
    fig.supxlabel("截至2023年底的臺北淨移入強度（占2014年選舉人，百分點）")
    fig.supylabel("2024國民黨政黨票率（占全部有效政黨票，%）")
    fig.tight_layout(rect=[0.02, 0.04, 1, 0.94])
    save(fig, "fig04b_migration_kmt_scatter.png")


def figure_05_rmcg():
    data = pd.read_csv(PROCESSED / "phase14_five_elections_summary.csv")
    labels = {"five": "五個優勢研究區", "other": "其餘24區", "city": "全市"}
    colors = {"five": ORANGE, "other": GRAY, "city": PURPLE}
    markers = {"five": "o", "other": "s", "city": "D"}

    fig, ax = plt.subplots(figsize=(10.5, 6.4))
    ax.axhline(0, color=GRAY, linewidth=1)
    for scope in ["five", "other", "city"]:
        z = data[data["scope"] == scope].sort_values("year")
        ax.plot(
            z["year"],
            z["gapK_minus_G"],
            color=colors[scope],
            marker=markers[scope],
            linewidth=2.4,
            markersize=6.5,
            label=labels[scope],
        )
    ax.set_title("市長—議員相對競爭差異（RMCG）", loc="left", pad=14)
    ax.set_xlabel("選舉年度")
    ax.set_ylabel("RMCG（百分點）")
    ax.set_xticks([2010, 2014, 2018, 2022, 2026])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{int(x)}"))
    ax.legend(loc="upper left", ncols=3)
    clean_axis(ax)
    save(fig, "fig05_rmcg_history.png")


def figure_06_shapley():
    data = pd.read_csv(PROCESSED / "phase11_district_decomposition.csv")
    factors = ["選舉人口", "投票率", "有效票比例", "候選人得票率"]
    codes = ["E", "T", "Q", "S"]
    values = np.array(
        [
            data[f"k_{code}_shapley"].sum() - data[f"g_{code}_shapley"].sum()
            for code in codes
        ]
    )
    y = np.arange(len(factors))
    colors = [TEAL if value < 0 else ORANGE for value in values]

    fig, ax = plt.subplots(figsize=(10.5, 6.3))
    ax.axvline(0, color=GRAY, linewidth=1.1)
    bars = ax.barh(y, values, color=colors, height=0.58)
    ax.set_title("2014至2026年國民黨新增領先的Shapley分解", loc="left", pad=14)
    ax.set_xlabel("對國民黨額外領先的票數貢獻")
    ax.set_yticks(y, factors)
    ax.invert_yaxis()
    clean_axis(ax, "x")
    for bar, value in zip(bars, values):
        ax.text(
            value + (450 if value >= 0 else -450),
            bar.get_y() + bar.get_height() / 2,
            signed(value, 0, "票"),
            va="center",
            ha="left" if value >= 0 else "right",
            fontsize=10.5,
        )
    save(fig, "fig06_shapley_decomposition.png")


def main():
    set_style()
    figure_01_history()
    figure_02_five_districts()
    figure_03_age_change()
    figure_04_scatter()
    figure_05_rmcg()
    figure_06_shapley()
    figure_07_kmt_scatter()
    print(f"Generated 7 figures in {OUT}")


if __name__ == "__main__":
    main()
