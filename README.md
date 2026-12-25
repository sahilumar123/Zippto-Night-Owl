# 🌙 Zippto Night Owl
## Night Delivery Profitability Analysis

### Project Overview
Zippto Night Owl is a data analytics project that evaluates whether midnight-to-4 AM delivery operations are financially sustainable.

The project analyses 16 weeks of order data across four cities using Python, Pandas, SQL and Streamlit.

## 🚀 Live Dashboard

**[Open Zippto Night Owl Dashboard](https://zippto-night-owl-3qxhqrq8ccjjkd73ccrmuv.streamlit.app/)**

Explore:
- City-wise and hour-band profitability
- Weekly order trends
- Contribution margin and unit economics
- Customer repeat-rate analysis
- Free-delivery experiment findings

## 📊 Project Summary

Analysed 340K+ raw order records using Python, Pandas and SQL to evaluate the profitability of Zippto's midnight-to-4 AM delivery operations.

Built an interactive Streamlit dashboard to explore city-wise performance, hourly trends, contribution margins, refunds and free-delivery experiment results.

Identified that Night operations generate repeat demand but currently lose ₹24.36 per order, providing data-driven recommendations for improving unit economics.

### Business Problem
Determine whether Night delivery operations generate sustainable contribution margin or create operating losses.

### Key Findings

| Metric | Result |
|---|---:|
| Raw order records | 340,249 |
| Delivered orders | 316,981 |
| Night share since launch | 16.89% |
| Day contribution margin/order | ₹94.88 |
| Night contribution margin/order | -₹24.36 |
| Night repeat rate | 85.72% |
| Free-delivery order lift | 14.85% |

### City-Level Findings
- Bengaluru recorded the highest net GMV.
- Hyderabad recorded the weakest Night contribution margin per order.
- Gurugram was the second weakest Night city.

### Technology Stack
- Python
- Pandas and NumPy
- SQL and SQLite
- Streamlit
- Statistical analysis
- Git and GitHub

### Project Structure

```text
Zippto-Night-Owl/
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
├── sql/
│   └── business_analysis.sql
├── src/
│   ├── load_sql_database.py
│   └── run_sql_analysis.py
├── dashboard/
│   └── app.py
├── reports/
│   ├── cfo_memo.md
│   └── final_report.md
├── README.md
└── requirements.txt
```

### Dashboard Features
- City, hour, week and experiment-group filters.
- Key performance indicators.
- Hourly order distribution.
- City-wise net GMV.
- Night versus Day profitability.
- Free-delivery experiment results.
- Business findings and filtered order exploration.

### Business Recommendation
Improve Night operating economics before expanding the service. Prioritise Hyderabad and Gurugram, investigate fixed store costs, and evaluate promotions based on contribution margin rather than order volume alone.

### Data Privacy
Raw and processed datasets and the local SQLite database are excluded from GitHub through `.gitignore`.

### Project Status
- [x] Data inspection
- [x] Data cleaning
- [x] Python business analysis
- [x] SQL analysis — all 12 questions
- [x] Streamlit dashboard development
- [x] CFO memo
- [x] Final report
- [ ] Public dashboard deployment
- [ ] Final walkthrough

**Conclusion:** Night demand is real, but demand growth alone does not guarantee profitability.