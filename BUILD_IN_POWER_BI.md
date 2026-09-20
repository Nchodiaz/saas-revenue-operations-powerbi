# Build in Power BI Desktop

Power BI Desktop is required to create the final `.pbix`. The repository contains every source,
measure, relationship and design decision needed to reproduce it.

## 1. Load the source tables

1. Open Power BI Desktop and choose **Get data → Text/CSV**.
2. Import all seven CSV files from `data/`.
3. Rename the tables to `DimDate`, `DimCustomer`, `DimPlan`, `DimRegion`,
   `FactMonthlyRevenue`, `FactMarketing` and `Targets`.
4. Apply the types described in `DATA_DICTIONARY.md`. Alternatively, create the `pDataFolder`
   parameter and reuse the patterns in `power-query/queries.pq`.

## 2. Build the semantic model

Create the relationships listed in `model/relationships.md`. Every relationship is one-to-many
with single-direction filtering from the dimension to the fact. Mark `DimDate[MonthStart]` as the
date table and hide keys from report view.

## 3. Add explicit measures

Create a table named `_Measures`, then add the measures from `dax/measures.dax`. Use display
folders: Revenue, Retention, Customers, Profitability, Acquisition and Targets.

## 4. Apply formatting

- Import `report/theme.json` from **View → Themes → Browse for themes**.
- Format MRR, ARR, revenue, profit, spend, CAC and LTV as euros.
- Format NRR, GRR, churn, gross margin, conversion and target attainment as percentages.
- Use `0` decimal places for customer, lead, ticket and SQL counts.

## 5. Build the four pages

Follow `report/REPORT_SPEC.md`. Use `assets/dashboard-preview.png` as the visual reference for the
executive page. Save the finished file as `SaaS-Revenue-Operations.pbix`.

## Model validation

Before publishing, confirm:

- December 2025 MRR matches `data/portfolio_metrics.json`.
- Each monthly MRR bridge reconciles to less than €0.01 difference.
- All dimension keys are unique and no fact keys are orphaned.
- NRR and logo churn return blank, not zero, when beginning balances are unavailable.
- Page slicers filter every visual as expected.

