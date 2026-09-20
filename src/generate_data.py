"""Generate a reproducible SaaS revenue operations star schema."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
SEED = 20260920


@dataclass(frozen=True)
class Plan:
    plan_id: str
    plan_name: str
    base_mrr: int
    included_seats: int
    gross_margin_rate: float
    support_tier: str


PLANS = [
    Plan("P01", "Starter", 220, 8, 0.74, "Standard"),
    Plan("P02", "Growth", 760, 30, 0.79, "Priority"),
    Plan("P03", "Scale", 2400, 100, 0.84, "Dedicated"),
]
REGIONS = [
    ("R01", "Iberia", "Spain"),
    ("R02", "DACH", "Germany"),
    ("R03", "France", "France"),
    ("R04", "Benelux", "Netherlands"),
    ("R05", "United Kingdom", "United Kingdom"),
]
INDUSTRIES = ["Technology", "Professional Services", "Retail", "Manufacturing", "Healthcare"]
CHANNELS = ["Organic", "Paid Search", "Partners", "Outbound", "Events"]
SEGMENTS = ["SMB", "Mid-Market", "Enterprise"]


def month_start(value: pd.Timestamp) -> pd.Timestamp:
    return value.to_period("M").to_timestamp()


def build_dimensions(rng: np.random.Generator) -> tuple[pd.DataFrame, ...]:
    dates = pd.date_range("2024-01-01", "2025-12-01", freq="MS")
    dim_date = pd.DataFrame(
        {
            "DateKey": dates.strftime("%Y%m%d").astype(int),
            "MonthStart": dates,
            "Year": dates.year,
            "Quarter": "Q" + dates.quarter.astype(str),
            "MonthNumber": dates.month,
            "MonthName": dates.strftime("%B"),
            "YearMonth": dates.strftime("%Y-%m"),
        }
    )
    dim_plan = pd.DataFrame([plan.__dict__ for plan in PLANS]).rename(
        columns={
            "plan_id": "PlanID",
            "plan_name": "PlanName",
            "base_mrr": "BaseMRR",
            "included_seats": "IncludedSeats",
            "gross_margin_rate": "GrossMarginRate",
            "support_tier": "SupportTier",
        }
    )
    dim_region = pd.DataFrame(REGIONS, columns=["RegionID", "Region", "Country"])

    customer_count = 480
    acquisition_months = rng.choice(dates[:20], size=customer_count, replace=True)
    segments = rng.choice(SEGMENTS, customer_count, p=[0.54, 0.34, 0.12])
    plan_map = {
        "SMB": [0.72, 0.26, 0.02],
        "Mid-Market": [0.14, 0.70, 0.16],
        "Enterprise": [0.02, 0.23, 0.75],
    }
    plan_ids = [rng.choice([p.plan_id for p in PLANS], p=plan_map[segment]) for segment in segments]
    industries = rng.choice(INDUSTRIES, customer_count, p=[0.28, 0.20, 0.18, 0.19, 0.15])
    channels = rng.choice(CHANNELS, customer_count, p=[0.25, 0.23, 0.20, 0.20, 0.12])
    region_ids = rng.choice(
        [r[0] for r in REGIONS], customer_count, p=[0.29, 0.20, 0.15, 0.13, 0.23]
    )
    dim_customer = pd.DataFrame(
        {
            "CustomerID": [f"C{value:04d}" for value in range(1, customer_count + 1)],
            "CustomerName": [
                f"Northstar Account {value:03d}" for value in range(1, customer_count + 1)
            ],
            "Segment": segments,
            "Industry": industries,
            "AcquisitionChannel": channels,
            "AcquisitionDate": pd.to_datetime(acquisition_months),
            "InitialPlanID": plan_ids,
            "RegionID": region_ids,
        }
    )
    return dim_date, dim_plan, dim_region, dim_customer


def build_revenue_fact(
    rng: np.random.Generator,
    dim_date: pd.DataFrame,
    dim_customer: pd.DataFrame,
) -> pd.DataFrame:
    plan_lookup = {plan.plan_id: plan for plan in PLANS}
    rows: list[dict[str, object]] = []

    for customer in dim_customer.itertuples(index=False):
        current_plan = plan_lookup[customer.InitialPlanID]
        segment_multiplier = {"SMB": 0.95, "Mid-Market": 1.15, "Enterprise": 1.35}[customer.Segment]
        current_mrr = round(current_plan.base_mrr * segment_multiplier * rng.uniform(0.88, 1.18), 2)
        active = True
        months_active = 0

        for date_row in dim_date.itertuples(index=False):
            month = pd.Timestamp(date_row.MonthStart)
            if month < customer.AcquisitionDate or not active:
                continue

            begin_mrr = 0.0 if months_active == 0 else current_mrr
            new_mrr = current_mrr if months_active == 0 else 0.0
            expansion_mrr = 0.0
            contraction_mrr = 0.0
            churn_mrr = 0.0
            is_churned = 0
            is_new = int(months_active == 0)

            support_lambda = {"Starter": 1.7, "Growth": 3.4, "Scale": 6.8}[current_plan.plan_name]
            support_tickets = int(rng.poisson(support_lambda))
            health_penalty = min(0.10, support_tickets * 0.008)
            churn_probability = {
                "SMB": 0.035,
                "Mid-Market": 0.021,
                "Enterprise": 0.012,
            }[customer.Segment] + health_penalty

            if months_active >= 3 and rng.random() < churn_probability:
                churn_mrr = begin_mrr
                current_mrr = 0.0
                active = False
                is_churned = 1
            elif months_active > 0:
                event_draw = rng.random()
                if event_draw < 0.12:
                    expansion_mrr = round(begin_mrr * rng.uniform(0.08, 0.28), 2)
                elif event_draw < 0.17:
                    contraction_mrr = round(begin_mrr * rng.uniform(0.06, 0.20), 2)
                current_mrr = round(begin_mrr + expansion_mrr - contraction_mrr, 2)

            end_mrr = current_mrr
            revenue = end_mrr
            hosting_cost = round(revenue * (1 - current_plan.gross_margin_rate), 2)
            support_cost = round(support_tickets * 18.0, 2)
            gross_profit = round(revenue - hosting_cost - support_cost, 2)
            nps = int(np.clip(rng.normal(52 - support_tickets * 2.2, 16), -20, 90))

            rows.append(
                {
                    "DateKey": date_row.DateKey,
                    "CustomerID": customer.CustomerID,
                    "PlanID": current_plan.plan_id,
                    "RegionID": customer.RegionID,
                    "BeginningMRR": round(begin_mrr, 2),
                    "NewMRR": round(new_mrr, 2),
                    "ExpansionMRR": round(expansion_mrr, 2),
                    "ContractionMRR": round(contraction_mrr, 2),
                    "ChurnMRR": round(churn_mrr, 2),
                    "EndingMRR": round(end_mrr, 2),
                    "RecognizedRevenue": round(revenue, 2),
                    "HostingCost": hosting_cost,
                    "SupportCost": support_cost,
                    "GrossProfit": gross_profit,
                    "SupportTickets": support_tickets,
                    "NPS": nps,
                    "IsActiveStart": int(begin_mrr > 0),
                    "IsNew": is_new,
                    "IsChurned": is_churned,
                    "IsActiveEnd": int(end_mrr > 0),
                }
            )
            months_active += 1

    return pd.DataFrame(rows)


def build_marketing_fact(
    rng: np.random.Generator,
    dim_date: pd.DataFrame,
    dim_customer: pd.DataFrame,
) -> pd.DataFrame:
    base_cac = {"Organic": 210, "Paid Search": 690, "Partners": 520, "Outbound": 860, "Events": 980}
    rows = []
    customer_month = dim_customer.assign(
        DateKey=dim_customer["AcquisitionDate"].dt.strftime("%Y%m%d").astype(int)
    )
    acquisitions = customer_month.groupby(["DateKey", "AcquisitionChannel"]).size()

    for date_row in dim_date.itertuples(index=False):
        for channel in CHANNELS:
            new_customers = int(acquisitions.get((date_row.DateKey, channel), 0))
            spend = round(max(0, new_customers * base_cac[channel] * rng.uniform(0.88, 1.16)), 2)
            sqls = max(new_customers, int(round(new_customers / rng.uniform(0.18, 0.34))))
            leads = max(sqls, int(round(sqls / rng.uniform(0.22, 0.42))))
            rows.append(
                {
                    "DateKey": date_row.DateKey,
                    "Channel": channel,
                    "Spend": spend,
                    "Leads": leads,
                    "SQLs": sqls,
                    "NewCustomers": new_customers,
                }
            )
    return pd.DataFrame(rows)


def build_targets(dim_date: pd.DataFrame, fact_revenue: pd.DataFrame) -> pd.DataFrame:
    monthly = fact_revenue.groupby("DateKey", as_index=False).agg(EndingMRR=("EndingMRR", "sum"))
    targets = dim_date[["DateKey"]].merge(monthly, on="DateKey", how="left").fillna(0)
    targets["MRRTarget"] = (targets["EndingMRR"].shift(1).fillna(7000) * 1.045).round(0)
    targets["NRRTarget"] = 1.02
    targets["LogoChurnTarget"] = 0.025
    targets["GrossMarginTarget"] = 0.72
    return targets.drop(columns="EndingMRR")


def validate(
    dim_date: pd.DataFrame,
    dim_plan: pd.DataFrame,
    dim_region: pd.DataFrame,
    dim_customer: pd.DataFrame,
    fact_revenue: pd.DataFrame,
    fact_marketing: pd.DataFrame,
) -> dict[str, float | int]:
    movement_delta = (
        fact_revenue["BeginningMRR"]
        + fact_revenue["NewMRR"]
        + fact_revenue["ExpansionMRR"]
        - fact_revenue["ContractionMRR"]
        - fact_revenue["ChurnMRR"]
        - fact_revenue["EndingMRR"]
    )
    checks = {
        "revenue_rows": len(fact_revenue),
        "marketing_rows": len(fact_marketing),
        "duplicate_customer_keys": int(dim_customer["CustomerID"].duplicated().sum()),
        "duplicate_date_keys": int(dim_date["DateKey"].duplicated().sum()),
        "duplicate_plan_keys": int(dim_plan["PlanID"].duplicated().sum()),
        "duplicate_region_keys": int(dim_region["RegionID"].duplicated().sum()),
        "orphan_customers": int(
            (~fact_revenue["CustomerID"].isin(dim_customer["CustomerID"])).sum()
        ),
        "orphan_dates": int((~fact_revenue["DateKey"].isin(dim_date["DateKey"])).sum()),
        "orphan_plans": int((~fact_revenue["PlanID"].isin(dim_plan["PlanID"])).sum()),
        "orphan_regions": int((~fact_revenue["RegionID"].isin(dim_region["RegionID"])).sum()),
        "max_mrr_movement_difference": float(movement_delta.abs().max()),
        "customers": len(dim_customer),
    }
    failed = {
        key: value
        for key, value in checks.items()
        if key.startswith(("duplicate", "orphan")) and value
    }
    if failed or checks["max_mrr_movement_difference"] > 0.01:
        raise ValueError(f"Model validation failed: {checks}")
    return checks


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    dim_date, dim_plan, dim_region, dim_customer = build_dimensions(rng)
    fact_revenue = build_revenue_fact(rng, dim_date, dim_customer)
    fact_marketing = build_marketing_fact(rng, dim_date, dim_customer)
    targets = build_targets(dim_date, fact_revenue)

    tables = {
        "dim_date": dim_date,
        "dim_plan": dim_plan,
        "dim_region": dim_region,
        "dim_customer": dim_customer,
        "fact_monthly_revenue": fact_revenue,
        "fact_marketing": fact_marketing,
        "targets": targets,
    }
    for name, frame in tables.items():
        frame.to_csv(DATA_DIR / f"{name}.csv", index=False, date_format="%Y-%m-%d")

    checks = validate(dim_date, dim_plan, dim_region, dim_customer, fact_revenue, fact_marketing)
    (DATA_DIR / "validation.json").write_text(json.dumps(checks, indent=2), encoding="utf-8")
    print(json.dumps(checks, indent=2))


if __name__ == "__main__":
    main()
