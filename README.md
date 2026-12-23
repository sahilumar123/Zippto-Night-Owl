# Zippto Night Owl — Night Delivery Profitability Analysis

## Project Overview

This project evaluates the profitability of Zippto's midnight delivery service (12 AM–4 AM IST) using 16 weeks of order, customer, experiment, and operational cost data.

The objective is to determine whether Night deliveries generate sustainable contribution margin and identify opportunities to improve profitability.

## Business Problem

Zippto introduced its Night delivery service on 28 September 2026. While the service may increase customer engagement and order frequency, its additional operating costs could affect profitability.

This analysis examines customer behaviour, delivery performance, refunds, operational costs, and the impact of a free-delivery experiment.

## Key Business Findings

| Metric | Result |
|---|---:|
| Cleaned delivered orders | 316,981 |
| Night share of post-launch orders | 16.89% |
| Day average order value | ₹575.30 |
| Night average order value | ₹475.08 |
| Day on-time delivery rate | 66.58% |
| Night on-time delivery rate | 80.31% |
| Day contribution margin per order | ₹94.88 |
| Night contribution margin per order | -₹24.36 |
| Night repeat customer rate | 85.72% |
| Day refund rate | 1.81% |
| Night refund rate | 2.72% |
| Free-delivery experiment order lift | 14.85% |

## City-Level Insights

- Bengaluru generated the highest post-launch net GMV.
- Hyderabad had the lowest Night contribution margin per order at -₹54.67.
- Bengaluru had the least negative Night contribution margin per order at -₹4.69.
- Night deliveries showed better on-time performance than Day deliveries, but their unit economics remained negative after allocating fixed Night store costs.

## Experiment Findings

The free-delivery group generated 14.85% more Night orders per assigned customer than the control group.

However, the free-delivery group had lower contribution per order. The observed order lift should therefore not be treated as proof of improved profitability.

## Tools and Technologies

- Python
- Pandas and NumPy
- Matplotlib / Seaborn
- Jupyter Notebook
- SQL
- Streamlit (planned dashboard)

## Project Structure

```text
Zippto-Night-Owl/
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
│   ├── 1_data_inspection.ipynb
│   ├── 2_data_quality.ipynb
│   └── 3_business_analysis.ipynb
├── sql/
├── src/
├── dashboard/
├── reports/
├── .gitignore
└── README.md
```

## Analysis Workflow

1. Inspect raw datasets and understand their structure.
2. Identify and correct data-quality issues.
3. Standardize timestamps into IST.
4. Remove duplicate order IDs and exclude test orders.
5. Calculate business KPIs and unit economics.
6. Evaluate the free-delivery experiment.
7. Compare profitability by city and hour band.
8. Build a dashboard and prepare business recommendations.

## Current Conclusion

Night delivery demonstrates promising customer engagement and delivery performance. However, after accounting for refunds, rider costs, packaging costs, and allocated fixed Night store costs, the service has negative contribution margin per order.

The findings suggest that Zippto should investigate operating costs, city-level performance, and delivery-fee strategy before expanding the service.

## Project Status

- [x] Data inspection
- [x] Data cleaning and quality checks
- [x] Business analysis — all 12 questions
- [x] Experiment analysis
- [x] City and hour-band unit economics
- [ ] SQL analysis
- [ ] Interactive dashboard
- [ ] CFO memo and final report
- [ ] Final project walkthrough