# SaaS Revenue Operations — Power BI

[![Power BI](https://img.shields.io/badge/Power%20BI-semantic%20model-F2C811?logo=powerbi&logoColor=black)](https://powerbi.microsoft.com/)
[![DAX](https://img.shields.io/badge/DAX-30%2B%20measures-2563EB)](dax/measures.dax)
[![Model](https://img.shields.io/badge/model-star%20schema-0F766E)](model/relationships.md)

Which subscription plan drove the largest loss of recurring revenue? This case study
uses synthetic B2B SaaS data to compare cancellations, account value and acquisition.

**[Open the Power BI project](powerbi/Revenue.pbip)** · [Refresh and verification guide](BUILD_IN_POWER_BI.md) · [Plan breakdown](reports/december-churn.csv)

Download the whole repository to keep the report, model and seven CSVs together.
This editable four-page project is pending a Power BI Desktop refresh and visual review.
The image below is a Python-generated design preview. No native screenshots or PBIX export are included.

![Executive dashboard design preview](assets/dashboard-preview.png)

## Business scenario

Leadership needs to understand why recurring revenue stopped growing, distinguish retention pressure
from the cessation of new acquisition in the synthetic scenario, and compare acquisition channels
when marketing activity exists. The report is designed to answer four questions:

1. Is MRR growth coming from acquisition or expansion?
2. Are churn and contraction eroding the installed base?
3. Which plans and regions produce attractive gross margins?
4. Which acquisition channels create customers efficiently?

## Executive findings

December 2025 closes with the following results:

| KPI | Result |
|---|---:|
| Monthly recurring revenue | **€264K** |
| Annual recurring revenue | **€3.17M** |
| Net revenue retention | **88.8%** |
| Logo churn | **6.3%** |
| Gross margin | **74.4%** |
| Active customers | **252** |
| MRR growth vs. Dec 2024 | **1.1%** |
| MRR target attainment | **85.0%** |

Expansion MRR does not offset contraction and churn, December target attainment falls to 85.0%,
and MRR ends only 1.1% above the prior year. New acquisition also stops after August 2025 by
construction of the synthetic dataset: spend, leads, SQLs and marketing new customers are all zero
in September–December. December therefore reflects both retention pressure and an acquisition
cutoff; the data do not establish that retention alone caused the slowdown.

### Which accounts warrant a retention review?

Seven cancellations on **Scale** accounted for **75.3% of December MRR lost to churn**.
Growth lost more customers, but each cancellation cost much less recurring revenue.

| Plan | Opening accounts | Cancellations | Logo churn | MRR lost to churn |
|---|---:|---:|---:|---:|
| Starter | 112 | 0 | 0.0% | €0.00 |
| Growth | 120 | 10 | 8.3% | €9,589.53 |
| Scale | 37 | 7 | 18.9% | €29,255.12 |
| **Total** | **269** | **17** | **6.3%** | **€38,844.65** |

[Download the plan breakdown](reports/december-churn.csv). The denominator for 75.3% is
gross recurring revenue lost to cancellations. After expansion (+€6,297.76), contraction
(−€634.26) and zero new MRR, the **net** change was −€33,181.15.

Review renewal history, support tickets and NPS for those seven accounts against retained
Scale customers before deciding on an intervention. One simulated month with 37 opening
accounts cannot establish a lasting pattern or the cause of the cancellations.

For acquisition efficiency use August 2025, the final active month. Spend of €15,090.34
brought 22 new customers from 287 leads and 83 sales-qualified leads (€685.92 CAC).
December CAC is undefined because no new customers were acquired.

## What this project demonstrates

- A Power BI-friendly star schema with two fact tables and four conformed dimensions.
- Explicit DAX measures for MRR, ARR, NRR, GRR, churn, gross margin, CAC and LTV:CAC.
- A complete MRR bridge: beginning + new + expansion − contraction − churn = ending MRR.
- Time intelligence, target variance and safe `DIVIDE` patterns.
- Power Query import patterns and typed CSV sources.
- A reusable report theme and a four-page dashboard specification.
- Git-friendly artifacts that can be code reviewed without opening a binary `.pbix`.

## Semantic model

MRR/ARR and retention are latest-visible-month snapshots; recognized revenue and marketing spend are additive. Global targets cannot be compared to region/plan/customer slices. LTV:CAC is a company-wide, single-month proxy, blank outside a comparable context; it is not realized cohort LTV. See [model relationships and filter rules](model/relationships.md).

```mermaid
flowchart LR
    Date[DimDate] --> Revenue[FactMonthlyRevenue]
    Date --> Marketing[FactMarketing]
    Date --> Targets[Targets]
    Customer[DimCustomer] --> Revenue
    Plan[DimPlan] --> Revenue
    Region[DimRegion] --> Revenue
```

The model follows Microsoft's guidance for a [Power BI star schema](https://learn.microsoft.com/power-bi/guidance/star-schema):
dimensions filter and group, while fact tables store consistently grained events and measures.

## DAX examples

```DAX
NRR % =
DIVIDE (
    [Beginning MRR] + [Expansion MRR] - [Contraction MRR] - [Churn MRR],
    [Beginning MRR]
)

Logo Churn % =
DIVIDE ( [Churned Customers], [Beginning Customers] )

Gross Margin % =
DIVIDE ( [Gross Profit], [Revenue] )
```

The full catalog is available in [`dax/measures.dax`](dax/measures.dax). Column references are
fully qualified and measure references are unqualified, following Microsoft's
[DAX reference guidance](https://learn.microsoft.com/dax/best-practices/dax-column-measure-references).

## Report pages

| Page | Decision supported |
|---|---|
| Executive overview | Revenue trajectory, retention, margin and target performance |
| Customer retention | Cancellations by plan, churn history and account health |
| Acquisition efficiency | Funnel conversion, spend, CAC and contextual LTV:CAC (August 2025 default) |
| Operations and margin | Support demand, NPS and plan economics |

See [report pages and filter behavior](report/REPORT_SPEC.md).

## Repository structure

```text
.
├── powerbi/                    # Revenue.pbip, report pages and import model
├── data/                       # Seven Power BI-ready CSV tables
├── dax/measures.dax            # Explicit DAX measures
├── model/relationships.md      # Cardinality and filter direction
├── power-query/queries.pq      # Reusable M import patterns
├── report/
│   ├── REPORT_SPEC.md          # Four-page report design
│   └── theme.json              # Power BI theme
├── reports/
│   └── saas-revenue-operations-powerbi.xlsx
├── src/                        # Reproducible synthetic data generator
├── tests/                      # Model and MRR bridge tests
├── BUILD_IN_POWER_BI.md        # Desktop build instructions
└── DATA_DICTIONARY.md
```

## Reproduce the synthetic data and preview (optional)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.generate_data
python -m src.portfolio_assets
pytest -q
```

The committed CSVs can be used directly. Follow [the Desktop guide](BUILD_IN_POWER_BI.md)
to set the source folder and refresh the report.

The Excel analytical handoff is available at
[`reports/saas-revenue-operations-powerbi.xlsx`](reports/saas-revenue-operations-powerbi.xlsx).

## Quality controls

The checks below concern the synthetic CSVs. The [Desktop checks](BUILD_IN_POWER_BI.md)
cover the separate DAX and filter validation still needed in Power BI.

- 5,308 customer-month revenue rows and 120 month-channel marketing rows.
- Zero duplicate dimension keys.
- Zero orphan customer, date, plan or region keys.
- Maximum MRR bridge difference below €0.01.
- Deterministic generation with seed `20260920`.
- Automated tests for model integrity and first-month MRR classification.

## Dataset disclosure

All company and customer data are synthetic. The generator creates a realistic but intentionally
challenging SaaS scenario for portfolio demonstration. It does not describe a real company and
must not be used as a performance benchmark.

## Author

**Ignacio Díaz Guidet** — Data Analyst · Power BI · DAX · SQL · Python

[LinkedIn](https://www.linkedin.com/in/nachodiazg/) · [GitHub](https://github.com/Nchodiaz)

