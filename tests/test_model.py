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
