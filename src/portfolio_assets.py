"""Build the dashboard preview and compact workbook payload from generated CSV files."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
ASSETS = ROOT / "assets"
WORK = ROOT / "work"


def monthly_summary() -> pd.DataFrame:
    revenue = pd.read_csv(DATA / "fact_monthly_revenue.csv")
    dates = pd.read_csv(DATA / "dim_date.csv", parse_dates=["MonthStart"])
    targets = pd.read_csv(DATA / "targets.csv")
    monthly = revenue.groupby("DateKey", as_index=False).agg(
        BeginningMRR=("BeginningMRR", "sum"),
        NewMRR=("NewMRR", "sum"),
        ExpansionMRR=("ExpansionMRR", "sum"),
        ContractionMRR=("ContractionMRR", "sum"),
        ChurnMRR=("ChurnMRR", "sum"),
        MRR=("EndingMRR", "sum"),
        Revenue=("RecognizedRevenue", "sum"),
        GrossProfit=("GrossProfit", "sum"),
        ActiveCustomers=("IsActiveEnd", "sum"),
        NewCustomers=("IsNew", "sum"),
        ChurnedCustomers=("IsChurned", "sum"),
        BeginningCustomers=("IsActiveStart", "sum"),
        SupportTickets=("SupportTickets", "sum"),
        AverageNPS=("NPS", "mean"),
    )
    monthly = monthly.merge(dates[["DateKey", "MonthStart", "YearMonth"]], on="DateKey")
    monthly = monthly.merge(targets, on="DateKey")
    monthly["NRR"] = np.where(
        monthly["BeginningMRR"] > 0,
        (
            monthly["BeginningMRR"]
            + monthly["ExpansionMRR"]
            - monthly["ContractionMRR"]
            - monthly["ChurnMRR"]
        )
        / monthly["BeginningMRR"],
        np.nan,
    )
    monthly["LogoChurn"] = np.where(
        monthly["BeginningCustomers"] > 0,
        monthly["ChurnedCustomers"] / monthly["BeginningCustomers"],
        np.nan,
    )
    monthly["GrossMargin"] = monthly["GrossProfit"] / monthly["Revenue"]
    monthly["TargetAttainment"] = monthly["MRR"] / monthly["MRRTarget"]
    monthly["NetNewMRR"] = (
        monthly["NewMRR"]
        + monthly["ExpansionMRR"]
        - monthly["ContractionMRR"]
        - monthly["ChurnMRR"]
    )
    return monthly.sort_values("DateKey")


def metrics(summary: pd.DataFrame) -> dict[str, float | int | str]:
    latest = summary.iloc[-1]
    prior_year = summary.iloc[-13]
    return {
        "as_of": latest["MonthStart"].strftime("%Y-%m-%d"),
        "mrr": round(float(latest["MRR"]), 2),
        "arr": round(float(latest["MRR"] * 12), 2),
        "nrr": round(float(latest["NRR"]), 4),
        "logo_churn": round(float(latest["LogoChurn"]), 4),
        "gross_margin": round(float(latest["GrossMargin"]), 4),
        "active_customers": int(latest["ActiveCustomers"]),
        "mrr_yoy_growth": round(float(latest["MRR"] / prior_year["MRR"] - 1), 4),
        "target_attainment": round(float(latest["TargetAttainment"]), 4),
        "revenue_rows": int(pd.read_json(DATA / "validation.json", typ="series")["revenue_rows"]),
    }


def churn_by_plan(date_key: int) -> pd.DataFrame:
    revenue = pd.read_csv(DATA / "fact_monthly_revenue.csv")
    plans = pd.read_csv(DATA / "dim_plan.csv")[["PlanID", "PlanName"]]
    result = (
        revenue.loc[revenue.DateKey == date_key]
        .merge(plans, on="PlanID", validate="many_to_one")
        .groupby("PlanName", as_index=False)
        .agg(OpeningAccounts=("IsActiveStart", "sum"), Cancellations=("IsChurned", "sum"),
             LostMRR=("ChurnMRR", "sum"))
    )
    result["LostMRR"] = result.LostMRR.round(2)
    result["LogoChurn"] = result.Cancellations / result.OpeningAccounts.replace(0, np.nan)
    total = result.LostMRR.sum()
    result["LostMRRShare"] = result.LostMRR / total if total else np.nan
    return result.sort_values("LostMRR", ascending=False).reset_index(drop=True)


def create_dashboard(summary: pd.DataFrame, headline: dict[str, float | int | str]) -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    fig = plt.figure(figsize=(16, 9), facecolor="#F8FAFC")
    grid = fig.add_gridspec(
        12, 24, left=0.085, right=0.98, top=0.86, bottom=0.07, hspace=1.4, wspace=1.4
    )

    fig.text(
        0.085, 0.955, "SaaS Revenue Operations", fontsize=23, fontweight="bold", color="#0F172A"
    )
    fig.text(
        0.085,
        0.915,
        "Executive design preview · synthetic data · Jan 2024–Dec 2025 · KPIs as of Dec 2025",
        color="#64748B",
    )

    cards = [
        ("MRR", f"€{headline['mrr'] / 1000:.0f}K"),
        ("ARR", f"€{headline['arr'] / 1_000_000:.2f}M"),
        ("NRR", f"{headline['nrr']:.1%}"),
        ("Logo churn", f"{headline['logo_churn']:.1%}"),
        ("Gross margin", f"{headline['gross_margin']:.1%}"),
        ("Active customers", f"{headline['active_customers']:,}"),
    ]
    for idx, (label, value) in enumerate(cards):
        ax = fig.add_subplot(grid[0:2, idx * 4 : idx * 4 + 4])
        ax.set_facecolor("#FFFFFF")
        for spine in ax.spines.values():
            spine.set_color("#E2E8F0")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.text(
            0.05,
            0.72,
            label.upper(),
            transform=ax.transAxes,
            fontsize=9,
            color="#64748B",
            fontweight="bold",
        )
        ax.text(
            0.05,
            0.22,
            value,
            transform=ax.transAxes,
            fontsize=22,
            color="#0F172A",
            fontweight="bold",
        )

    trend = fig.add_subplot(grid[3:8, 0:15])
    trend.set_facecolor("#FFFFFF")
    trend.plot(summary["MonthStart"], summary["MRR"], color="#2563EB", linewidth=2.8, label="MRR")
    trend.plot(
        summary["MonthStart"],
        summary["MRRTarget"],
        color="#94A3B8",
        linewidth=1.8,
        linestyle="--",
        label="Target",
    )
    trend.fill_between(summary["MonthStart"], summary["MRR"], color="#DBEAFE", alpha=0.65)
    trend.set_title("Monthly recurring revenue", loc="left", fontweight="bold", color="#0F172A")
    trend.set_xlim(summary["MonthStart"].min(), summary["MonthStart"].max())
    trend.legend(frameon=False, loc="upper left")
    trend.grid(axis="y", color="#E2E8F0", linewidth=0.8)
    trend.spines[["top", "right", "left"]].set_visible(False)
    trend.tick_params(colors="#64748B")
    trend.yaxis.set_major_formatter(lambda value, _: f"€{value / 1000:.0f}K")

    latest = summary.iloc[-1]
    movement_labels = ["New", "Expansion", "Contraction", "Churn"]
    movement_values = [
        latest["NewMRR"],
        latest["ExpansionMRR"],
        -latest["ContractionMRR"],
        -latest["ChurnMRR"],
    ]
    movement = fig.add_subplot(grid[3:8, 16:24])
    movement.set_facecolor("#FFFFFF")
    colors = ["#2563EB", "#0F766E", "#F59E0B", "#DC2626"]
    movement.bar(movement_labels, movement_values, color=colors, width=0.62)
    movement.axhline(0, color="#94A3B8", linewidth=1)
    movement.set_title("MRR movements · Dec 2025", loc="left", fontweight="bold", color="#0F172A")
    movement.grid(axis="y", color="#E2E8F0", linewidth=0.8)
    movement.spines[["top", "right", "left"]].set_visible(False)
    movement.tick_params(axis="x", labelrotation=18, colors="#64748B")
    movement.tick_params(axis="y", colors="#64748B")
    movement.yaxis.set_major_formatter(lambda value, _: f"€{value / 1000:.0f}K")

    region = pd.read_csv(DATA / "fact_monthly_revenue.csv").query("DateKey == 20251201")
    region = region.groupby("RegionID", as_index=False)["EndingMRR"].sum()
    region = region.merge(pd.read_csv(DATA / "dim_region.csv"), on="RegionID").sort_values(
        "EndingMRR"
    )
    region_ax = fig.add_subplot(grid[9:12, 0:10])
    region_ax.set_facecolor("#FFFFFF")
    region_ax.barh(region["Region"], region["EndingMRR"], color="#2563EB")
    region_ax.set_title("MRR by region", loc="left", fontweight="bold", color="#0F172A")
    region_ax.grid(axis="x", color="#E2E8F0", linewidth=0.8)
    region_ax.spines[["top", "right", "left", "bottom"]].set_visible(False)
    region_ax.tick_params(colors="#64748B")
    region_ax.xaxis.set_major_formatter(lambda value, _: f"€{value / 1000:.0f}K")

    insights = fig.add_subplot(grid[9:12, 11:24])
    insights.set_facecolor("#FFFFFF")
    insights.set_xticks([])
    insights.set_yticks([])
    for spine in insights.spines.values():
        spine.set_color("#E2E8F0")
    insights.text(
        0.04,
        0.80,
        "Management takeaways",
        transform=insights.transAxes,
        fontsize=12,
        fontweight="bold",
        color="#0F172A",
    )
    churn = churn_by_plan(20251201)
    churn.round(6).to_csv(ROOT / "reports" / "december-churn.csv", index=False)
    top = churn.iloc[0]
    bullets = [
        f"{top.PlanName} accounts drove {top.LostMRRShare:.1%} of MRR lost to cancellations.",
        f"Review renewals and support history for the {int(top.Cancellations)} lost accounts.",
        "The synthetic scenario stops new acquisition after August.",
    ]
    for idx, bullet in enumerate(bullets):
        insights.text(
            0.05,
            0.56 - idx * 0.22,
            f"•  {bullet}",
            transform=insights.transAxes,
            fontsize=10.5,
            color="#334155",
        )

    fig.savefig(ASSETS / "dashboard-preview.png", dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)


def build_payload(summary: pd.DataFrame, headline: dict[str, float | int | str]) -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    validation = json.loads((DATA / "validation.json").read_text(encoding="utf-8"))
    dictionary = [
        ["Table", "Grain", "Purpose"],
        [
            "FactMonthlyRevenue",
            "Customer × month",
            "MRR movements, revenue, margin, support and NPS",
        ],
        ["FactMarketing", "Month × channel", "Spend, leads, SQLs and new customers"],
        ["DimCustomer", "Customer", "Segment, industry, channel and acquisition date"],
        ["DimDate", "Month", "Calendar filtering and time intelligence"],
        ["DimPlan", "Plan", "Pricing, included seats and margin assumptions"],
        ["DimRegion", "Region", "Geographic grouping"],
        ["Targets", "Month", "MRR, NRR, churn and gross margin targets"],
    ]
    payload = {
        "headline": headline,
        "monthly": [
            summary.columns.tolist(),
            *summary.astype(object).where(pd.notna(summary), None).values.tolist(),
        ],
        "validation": [["Check", "Value"], *[[key, value] for key, value in validation.items()]],
        "dictionary": dictionary,
    }
    (WORK / "workbook_payload.json").write_text(json.dumps(payload, default=str), encoding="utf-8")


def main() -> None:
    summary = monthly_summary()
    headline = metrics(summary)
    create_dashboard(summary, headline)
    build_payload(summary, headline)
    (DATA / "portfolio_metrics.json").write_text(json.dumps(headline, indent=2), encoding="utf-8")
    print(json.dumps(headline, indent=2))


if __name__ == "__main__":
    main()
