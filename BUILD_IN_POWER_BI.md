# Open the editable Power BI project

The project contains a PBIR report and an import model in TMSL format. All data are synthetic.
The report definition files have been checked against the Microsoft JSON schemas. Desktop rendering,
Power Query execution and DAX evaluation are still pending.

1. Download and extract the complete repository. Keep both subfolders beside [Revenue.pbip](powerbi/Revenue.pbip).
2. In Power BI Desktop, open `powerbi/Revenue.pbip`. The shortcut points to `Revenue.Report`, which references `Revenue.SemanticModel` by relative path.
3. In **Transform data → Edit parameters**, change `pDataFolder` from the example `C:\SaaS\data` to the absolute path of this checkout's `data` directory, without a trailing slash.
4. Apply the change and refresh. No cache or credentials are checked in. Confirm that all seven CSV queries load.
5. Check the [four report pages](report/REPORT_SPEC.md). Follow the acceptance checks below before exporting a PBIX, screenshots or a PDF.

The [model](powerbi/Revenue.SemanticModel/model.bim) contains the import queries, six relationships and 39 measures.
Measures live on the two fact tables. The [DAX catalog](dax/measures.dax) and [Power Query recipes](power-query/queries.pq)
are readable references. The date dimension is monthly, so leave daily time intelligence disabled.
The report uses a built-in base theme. The [alternative theme](report/theme.json) is optional.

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
- December, Scale plan only, shows 7 cancellations from 37 opening accounts, €29,255.12 churn MRR and a blank global target.
- Changing the month should update the cards and tables while the trend chart retains its full time axis.
