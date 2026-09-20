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

Mark `DimDate` as the date table using `DimDate[MonthStart]`. Sort `DimDate[MonthName]` by
`DimDate[MonthNumber]`. Hide all surrogate keys from report view.

