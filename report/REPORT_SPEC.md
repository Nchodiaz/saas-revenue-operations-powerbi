# Report specification

## Page 1 — Executive overview

- Slicers: month, region, segment and plan. Default to December 2025; if several months are selected, recurring-revenue snapshots and the MRR bridge describe the latest selected month. Global target comparisons are blank under region, segment or plan filters.
- Cards: MRR, ARR, NRR, logo churn, gross margin and MRR target attainment.
- Line chart: MRR and MRR target by month.
- Waterfall: New MRR + Expansion MRR − Contraction MRR − Churn MRR.
- Bar chart: MRR by region.
- Narrative: target gap, retention pressure and the synthetic acquisition cutoff after August. Do not attribute the December slowdown solely to retention.

## Page 2 — Customer retention

- Cards: active customers, new customers, churned customers and ARPA.
- Matrix: acquisition cohort on rows, months since acquisition on columns, retained logo rate as values.
- Scatter: customer MRR vs support tickets, colored by segment.
- Table: accounts with high MRR, high support volume and below-average NPS.

## Page 3 — Acquisition efficiency

The marketing fact has month-channel grain; it has no customer, plan or region relationship. Use month/channel context on this page and do not imply segment-level acquisition costs.

- Default to August 2025, the last active acquisition month. September–December have zero acquisition activity by construction; CAC should be blank when no new customers exist.
- Cards: marketing spend, new customers, CAC and a company-wide single-month LTV:CAC proxy. The ratio is blank for multi-month, channel, customer, plan or region filters; do not present channel-specific or realized cohort LTV.
- Funnel: leads → sales-qualified leads → new customers.
- Combo chart: spend and new customers by month.
- Bar chart: CAC by acquisition channel.

## Page 4 — Operations and margin

- Cards: revenue, gross profit, gross margin and tickets per customer.
- Bar chart: gross margin by plan.
- Heatmap: support tickets by region and plan.
- Line chart: average NPS and tickets per customer by month.

## Visual standards

- Canvas: 16:9, white background, 24 px page margins.
- Primary: `#2563EB`; retention: `#0F766E`; risk: `#DC2626`; ink: `#0F172A`.
- Currency: whole euros on cards; compact thousands in chart axes.
- Rates: one decimal place. Counts: whole numbers.
- Keep visual titles sentence case and show definitions in tooltips rather than subtitles.

