# Revenue report

All four pages use synthetic data. Month selectors default to December 2025 except for acquisition. The month selector leaves each trend chart unfiltered so the selected period can be read in context. The checks below describe the intended behavior pending Desktop verification.

## 1. Executive overview

Compare recurring revenue with the global target, inspect the regional mix and reconcile monthly movements by plan. The table shows contraction and churn as positive amounts to subtract. Select a region, segment or plan to focus on a subset. The global target and attainment should then be blank.

## 2. Customer retention

Use the cancellation bar chart and churn trend to distinguish the number of lost accounts from their monthly value. Select Scale and inspect the account table for service issues. Ticket counts and NPS are descriptive evidence only. Clear filters before comparing with the [December plan breakdown](../reports/december-churn.csv).

## 3. Acquisition efficiency

August 2025 was the last month with acquisition activity. Review the customer trend, CAC by channel and funnel table. Marketing has month and channel detail only. The LTV to CAC proxy is defined for a single month and all channels together. It should disappear on channel selection. December CAC should be blank.

## 4. Operations and margin

Compare margin by plan, review the trend in tickets per active customer and inspect support demand by region and plan. Revenue and gross profit sum over the selected months. Tickets per customer uses the latest visible month.
