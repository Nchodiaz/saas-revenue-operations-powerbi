# Build in Power BI Desktop

Power BI Desktop is required to create the final `.pbix`. The repository contains every source,
measure, relationship and design decision needed to reproduce it.

## 1. Load the source tables

1. Open Power BI Desktop and choose **Get data → Text/CSV**.
2. Import all seven CSV files from `data/`.
3. Rename the tables to `DimDate`, `DimCustomer`, `DimPlan`, `DimRegion`,
   `FactMonthlyRevenue`, `FactMarketing` and `Targets`.
4. Apply the types described in `DATA_DICTIONARY.md`. Alternatively, create the `pDataFolder`
   parameter and reuse the patterns in `power-query/queries.pq`. Use **Change Type → Using Locale**
   with English (United States) for CSV type conversion if importing manually: the files use dot decimals.
   The supplied M recipes explicitly set `en-US`; source parsing is separate from euro/Spanish display formatting.
   See [Power Query type conversion](https://learn.microsoft.com/en-us/powerquery-m/table-transformcolumntypes).

## 2. Build the semantic model

Create the relationships listed in `model/relationships.md`. Every relationship is one-to-many
with single-direction filtering from the dimension to the fact. `DimDate` has one record per month, so do not mark it as a daily date table. Use `YearMonth` and hide keys from report view. Follow the [grain and filter rules](model/relationships.md).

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

- On a Spanish-locale Desktop refresh, verify 5,308 revenue rows, 120 marketing rows, C0001 November 2024 EndingMRR = €240.74 and January 2024 NRRTarget = 1.02 (102%), with no conversion errors.
- December 2025 MRR is €264,133.24; November is €297,314.39. December ARR is €3,169,598.88.
- Selecting November and December together returns December MRR (€264,133.24), not their sum (€561,447.63). The MRR target is €310,694 and prior-month MRR remains November (€297,314.39), even when December alone is selected.
- When region, plan or a customer attribute is filtered, global target comparisons are blank; acquisition visuals are scoped to date/channel only.
- Each monthly MRR bridge reconciles to less than €0.01 difference.
- All dimension keys are unique and no fact keys are orphaned.
- NRR and logo churn return blank, not zero, when beginning balances are unavailable.
- August 2025 all-channel marketing: €15,090.34 spend, 287 leads, 83 SQLs, 22 new customers, CAC €685.92. September–December: zero spend, leads, SQLs and new customers; CAC and LTV:CAC are blank for December alone.
- LTV:CAC is a single-month company-wide proxy: blank with multi-month or direct channel/customer/plan/region filtering. Confirm the August unfiltered context has aligned denominators; do not claim a realized cohort LTV.
- Page slicers filter only the visuals supported by their fact grain; test all four pages in Desktop.

The December 2026 audit reproduced the CSV data and reconciled monthly figures independently in Python. DAX measure definitions were reviewed for month-grain semantics, but they still need the native Power BI Desktop checks above before a final report is published.

