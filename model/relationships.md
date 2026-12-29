# Semantic model relationships

All relationships use single-direction filtering from dimension to fact.

| From | Cardinality | To | Active |
|---|---:|---|---|
| `DimDate[DateKey]` | 1:* | `FactMonthlyRevenue[DateKey]` | Yes |
| `DimDate[DateKey]` | 1:* | `FactMarketing[DateKey]` | Yes |
| `DimDate[DateKey]` | 1:* | `Targets[DateKey]` | Yes |
| `DimCustomer[CustomerID]` | 1:* | `FactMonthlyRevenue[CustomerID]` | Yes |
| `DimPlan[PlanID]` | 1:* | `FactMonthlyRevenue[PlanID]` | Yes |
| `DimRegion[RegionID]` | 1:* | `FactMonthlyRevenue[RegionID]` | Yes |

`DimDate` is a month-grain dimension (one row per month), not a contiguous daily calendar. Do **not** mark it as a Power BI date table or use daily classic time intelligence. `MRR Previous Month` explicitly filters the preceding calendar month. Sort `DimDate[MonthName]` by `DimDate[MonthNumber]`; use `YearMonth` on multi-year axes. Hide surrogate keys.

Revenue facts are customer-month grain, marketing facts are month-channel grain, and targets are global month grain. Customer, plan and region do not filter marketing or targets. Target measures return blank for those dimensional filters; do not compare a filtered segment against a global target. Use date/channel filtering only on the acquisition page. The LTV input used in LTV:CAC is a company-wide monthly estimate based on ARPA, gross margin and logo churn, not a measured cohort lifetime value. LTV:CAC requires one calendar month and no direct filters on either fact or customer/plan/region dimensions; channel filtering affects CAC, not LTV, so the ratio returns blank in that context. For multi-month selections, MRR, ARR, the MRR bridge, active/customer movement counts, NRR, GRR and logo churn describe the latest visible month; recognized revenue, gross profit and marketing spend remain additive over the selected months.

