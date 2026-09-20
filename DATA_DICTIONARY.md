# Data dictionary

## FactMonthlyRevenue

Grain: one row per customer per active month.

| Column | Type | Definition |
|---|---|---|
| `DateKey` | whole number | Month key in `YYYYMMDD` format |
| `CustomerID` | text | Synthetic customer identifier |
| `PlanID` | text | Subscription plan key |
| `RegionID` | text | Customer region key |
| `BeginningMRR` | fixed decimal | MRR at the start of the month |
| `NewMRR` | fixed decimal | MRR from newly acquired customers |
| `ExpansionMRR` | fixed decimal | Positive MRR change from existing customers |
| `ContractionMRR` | fixed decimal | MRR reduction before full churn |
| `ChurnMRR` | fixed decimal | MRR lost from churned customers |
| `EndingMRR` | fixed decimal | Beginning + New + Expansion − Contraction − Churn |
| `RecognizedRevenue` | fixed decimal | Monthly subscription revenue used in this simulation |
| `HostingCost` | fixed decimal | Simulated delivery cost based on plan margin |
| `SupportCost` | fixed decimal | Support tickets × €18 |
| `GrossProfit` | fixed decimal | Revenue − hosting cost − support cost |
| `SupportTickets` | whole number | Tickets opened in the month |
| `NPS` | whole number | Simulated customer score from −20 to 90 |
| `IsActiveStart` | 0/1 | Customer had beginning MRR |
| `IsNew` | 0/1 | Customer was acquired in the month |
| `IsChurned` | 0/1 | Customer fully churned in the month |
| `IsActiveEnd` | 0/1 | Customer had ending MRR |

## FactMarketing

Grain: one row per month and acquisition channel.

| Column | Type | Definition |
|---|---|---|
| `Spend` | fixed decimal | Simulated channel spend |
| `Leads` | whole number | Top-of-funnel leads |
| `SQLs` | whole number | Sales-qualified leads |
| `NewCustomers` | whole number | Customers acquired through the channel |

## Dimensions and targets

- `DimDate`: monthly calendar from January 2024 through December 2025.
- `DimCustomer`: 480 synthetic accounts with segment, industry, channel and region.
- `DimPlan`: Starter, Growth and Scale plan economics.
- `DimRegion`: Iberia, DACH, France, Benelux and United Kingdom.
- `Targets`: monthly MRR, NRR, logo churn and gross margin targets.

