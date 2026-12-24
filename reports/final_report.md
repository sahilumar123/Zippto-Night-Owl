# Zippto Night Owl
## Night Delivery Profitability Analysis

**Project:** Zippto Night Owl — Data Analyst Project  
**Prepared by:** Sahil Umar  
**Analysis period:** 16 weeks  
**Night service launch:** 28 September 2026

---

## 1. Executive Summary

This project evaluates whether Zippto's midnight-to-4 AM delivery operations are financially sustainable. The analysis covers order performance, revenue, contribution margin, customer behaviour, refunds, city-level economics and a free-delivery experiment.

The central finding is that Night operations generate customer demand but currently have negative contribution margin.

## 2. Business Problem

Zippto needs to understand whether its Night delivery service creates sustainable financial value or increases operating losses.

The analysis focuses on customer demand, operational efficiency, revenue, refunds and operating costs.

## 3. Project Objectives

- Evaluate Night versus Day performance.
- Calculate contribution margin per order.
- Identify city-level profitability differences.
- Examine Night customer repeat behaviour.
- Evaluate the free-delivery experiment.
- Present findings through an interactive dashboard.
- Recommend business improvements.

## 4. Dataset Overview

The project uses six main data sources:

- Orders
- Customers
- Experiment assignments
- Rider costs by hour
- Riders
- Stores

The raw orders dataset contains 340,249 rows before cleaning.

## 5. Data Quality and Cleaning

The cleaning process addressed:

- Duplicate order IDs.
- Inconsistent city names.
- UTC timestamps from the legacy POS system.
- Missing delivery-time values.
- Test orders.
- Refund records linked to original orders.

A total of 3,702 extra rows were removed through order-ID deduplication. The cleaned dataset contains 336,547 unique order records.

There were 102,224 raw rows with UTC timestamps, which were converted to IST.

## 6. Methodology

The project used Python, Pandas, SQL and statistical analysis.

Night orders were defined as orders placed from 00:00 to 03:59 IST. Day orders covered all other hours.

The Night service launch date was 28 September 2026.

Contribution margin considered revenue after discounts, delivery fees, rider costs, packaging costs, refund impact and applicable Night store costs.

## 7. Business Analysis Results

| Metric | Result |
|---|---:|
| Delivered orders | 316,981 |
| Night share since launch | 16.89% |
| Day AOV | ₹575.30 |
| Night AOV | ₹475.08 |
| Day on-time rate | 66.58% |
| Night on-time rate | 80.31% |
| Day CM/order | ₹94.88 |
| Night CM/order | -₹24.36 |
| Night repeat rate | 85.72% |
| Day refund rate | 1.81% |
| Night refund rate | 2.72% |

## 8. City-Level Analysis

Bengaluru recorded the highest net GMV since launch at ₹32,123,771.74.

Hyderabad had the weakest Night contribution margin at -₹54.67 per order, followed by Gurugram at -₹53.49.

Bengaluru had the least negative Night contribution margin at -₹4.69 per order.

## 9. Free-Delivery Experiment

The free-delivery group recorded 0.7467 Night orders per assigned user compared with 0.6501 for the control group.

This represents a 14.85% increase.

The customer-level Welch t-test produced a p-value of approximately 1.66 × 10⁻¹⁰, indicating a statistically significant difference in Night orders per assigned user.

However, the treatment group's final contribution margin was -₹46.37 per order, compared with -₹23.19 for the control group.

Higher order volume did not translate into better unit economics.

## 10. SQL Analysis

SQL was used to answer all 12 required business questions.

The SQL analysis covered delivered orders, net GMV, Night share, AOV, on-time performance, contribution margin, city profitability, repeat rate, refund rate, duplicate records, timestamp quality and the free-delivery experiment.

## 11. Dashboard

An interactive Streamlit dashboard was developed to present:

- Key performance indicators.
- Night versus Day profitability.
- Hourly order distribution.
- City-wise net GMV.
- City-wise Night profitability.
- Free-delivery experiment results.
- Business question answers.
- Filtered order exploration.

Dashboard filters include city, hour range, week and experiment group.

## 12. Testing and Validation

The Python analysis and SQL results were compared for the business metrics.

The SQL queries executed successfully. The dashboard was tested locally, including data loading and interactive filtering.

## 13. Limitations

- The analysis covers a limited 16-week period.
- Contribution margin depends on the supplied cost assumptions.
- Allocated store costs may differ from actual city-level accounting.
- The experiment measures Night orders per assigned user, not long-term customer value.
- The results do not establish long-term profitability.

## 14. Business Recommendations

1. Review Night operating costs in Hyderabad and Gurugram.
2. Improve Night contribution margin before expanding service.
3. Avoid broad free-delivery promotions without profitability validation.
4. Monitor refund rates and repeat customer behaviour.
5. Reassess city-level economics after cost optimisation.

## 15. Conclusion

The analysis shows that Zippto's Night service attracts repeat customers and achieves a higher on-time delivery rate than Day operations. However, Night contribution margin remains negative.

The business should focus on improving unit economics rather than increasing order volume alone.

---

**End of Report**


## 16. AI Assistance and Critical Evaluation

### Where AI Helped

AI assistance was used to support Python and SQL development, understand data-cleaning approaches, troubleshoot errors, structure business analysis and improve the presentation of findings.

It also helped explain statistical testing and translate analytical results into business recommendations.

### How Results Were Validated

AI-generated suggestions and calculations were not accepted without checking them.

- Python analysis was used to calculate the business metrics.
- SQL queries were executed independently against the SQLite database.
- Key SQL results were compared with the Python analysis.
- Data-cleaning decisions were checked against the original dataset.
- Statistical test results were reviewed before drawing conclusions.

### One Issue Identified

During SQL analysis, inconsistent city-name aliases caused some city-level results to be grouped separately. This also affected the allocation of fixed Night store costs.

The SQL logic was corrected by standardising city names before aggregation, and the corrected results were checked against the Python calculations.

### Key Learning

AI is useful for accelerating development and explaining technical concepts, but the analyst remains responsible for validating calculations, understanding assumptions and making business decisions.