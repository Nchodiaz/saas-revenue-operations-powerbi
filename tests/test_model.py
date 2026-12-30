import numpy as np

from src.generate_data import build_dimensions, build_marketing_fact, build_revenue_fact, validate


def test_generated_star_schema_reconciles() -> None:
    rng = np.random.default_rng(20260920)
    dim_date, dim_plan, dim_region, dim_customer = build_dimensions(rng)
    fact_revenue = build_revenue_fact(rng, dim_date, dim_customer)
    fact_marketing = build_marketing_fact(rng, dim_date, dim_customer)

    checks = validate(
        dim_date,
        dim_plan,
        dim_region,
        dim_customer,
        fact_revenue,
        fact_marketing,
    )

    assert checks["max_mrr_movement_difference"] <= 0.01
    assert checks["orphan_customers"] == 0
    assert checks["orphan_dates"] == 0


def test_first_customer_month_is_new_mrr() -> None:
    rng = np.random.default_rng(20260920)
    dim_date, _, _, dim_customer = build_dimensions(rng)
    fact_revenue = build_revenue_fact(rng, dim_date, dim_customer)
    first_rows = fact_revenue.sort_values("DateKey").groupby("CustomerID").first()

    assert (first_rows["BeginningMRR"] == 0).all()
    assert (first_rows["NewMRR"] == first_rows["EndingMRR"]).all()
    assert (first_rows["IsNew"] == 1).all()


def test_december_churn_breakdown_matches_monthly_bridge() -> None:
    from src.portfolio_assets import churn_by_plan, monthly_summary

    plans = churn_by_plan(20251201)
    december = monthly_summary().query("DateKey == 20251201").iloc[0]
    assert plans.OpeningAccounts.sum() == december.BeginningCustomers
    assert plans.Cancellations.sum() == december.ChurnedCustomers
    assert np.isclose(plans.LostMRR.sum(), december.ChurnMRR)
    assert np.isclose(plans.LostMRRShare.sum(), 1)
    scale = plans.set_index("PlanName").loc["Scale"]
    assert scale.Cancellations == 7
    assert round(scale.LostMRRShare * 100, 1) == 75.3
