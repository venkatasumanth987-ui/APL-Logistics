# APL Logistics | Supply Chain Profitability Dashboard

**Which markets generate the most profit, and which retain the most per sale?** Compare both rankings, identify products with thin margins and test how a new discount could change profit.

![Python](https://img.shields.io/badge/Python-306998?style=flat-square&logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?style=flat-square&logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=flat-square&logo=plotly&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)

## 🌐 Live Demo

[![APL Logistics Live Demo](https://img.shields.io/badge/APL_Logistics-Live_Demo-gold?style=for-the-badge&logo=googlechrome&logoColor=white)](https://apl-logistics-dashboard-mq9jskoiatce2qsftidnxm.streamlit.app/)

**Live Website:** [Explore APL Logistics](https://apl-logistics-dashboard-mq9jskoiatce2qsftidnxm.streamlit.app/)

> [!NOTE]
> The project video covers the original case study of **180,519 records**. The public dashboard generates **18,000 synthetic records** with a fixed seed. The tables and examples below use the demo so you can reproduce them without private customer data.

## 📄 Research Report

[![Read the report](https://img.shields.io/badge/Research_Report-Read_PDF-12645B?style=for-the-badge&logo=readthedocs&logoColor=white)](reports/APL_Logistics_IEEE_Research_Paper.pdf)

**[Customer Profitability and Discount Margin Analysis: An APL Logistics Case Study](reports/APL_Logistics_IEEE_Research_Paper.pdf)** · Boddapati Venkata Sumanth · 3 pages

[Zenodo DOI: 10.5281/zenodo.25630571](https://doi.org/10.5281/zenodo.25630571)

The report examines 59,491 completed records from the original case study. The margin gap between full-price and discounted sales fell from 1.16 to 0.87 percentage points after adjusting for product and market mix.

## 🎥 Video Walkthroughs

[![Watch the project video](https://img.shields.io/badge/APL_Logistics-Project_Video-CC0000?style=for-the-badge&logo=youtube&logoColor=white)](https://youtu.be/9iERgiap0kI)
[![Watch the internship video](https://img.shields.io/badge/Unified_Mentor-Internship_Experience-26354F?style=for-the-badge&logo=youtube&logoColor=white)](https://youtu.be/OoByWaLL6MQ)

- **Project** · [Supply chain and profitability analytics](https://youtu.be/9iERgiap0kI) · [Download MP4 (1 min)](videos/APL_Logistics.mp4?raw=true)
- **Internship** · [Lessons from both projects at Unified Mentor](https://youtu.be/OoByWaLL6MQ) · [Download MP4 (1 min)](videos/Internship.mp4?raw=true)

## About the Project

High sales can hide weak margins. This Unified Mentor project compares customers, products and markets to identify where a pricing review could have the greatest effect. A simulator lets you test a proposed discount without changing the recorded figures.

The dashboard opens with order status set to **COMPLETE**. Use the sidebar to narrow the selection by location, customer segment, category, product or recorded discount. Choose **Reset filters** to reproduce the figures below.

## Project at a Glance

| Measure | Value |
| --- | ---: |
| Completed records | 12,775 |
| Customers | 2,393 |
| Markets | 5 |
| Net sales | 5,946,094.66 |
| Total profit | 849,717.32 |
| Profit margin | 14.29% |

## Dashboard Views

| View | What to explore |
| --- | --- |
| Overview | Switch between profit, net sales and margin. Explore regions, countries and shipping duration. |
| Customers | Compare the five highest and lowest customer profits, search by ID and view segment contributions. |
| Products | Explore the category heatmap, compare sales with margin and isolate products with losses. |
| Discounts | Compare full-price and discounted records, then test a proposed discount. |

## Three Questions to Try

1. **Does the profit leader also have the highest margin?** In **Overview**, switch from **Profit** to **Margin %**. Europe leads in profit at 273,479.18. Africa leads in margin at 15.68%, just ahead of Europe at 15.61%.
2. **Which products deserve a pricing review?** In **Products**, choose **High sales, low margin**. Hover over the category heatmap to see how many records support each margin.
3. **What if every completed record received a 10% discount?** Reset filters, open **Discounts** and set the proposed rate to 10%. Compare the results below.

## Methodology

1. **Select a population.** Group the filtered records by customer, product or destination. Count records because the source lacks unique order IDs.
2. **Calculate margin.** Divide total profit by net sales after discounts. This weights each record by its sales value.
3. **Classify customers.** Round account profit to cents before identifying losses. High-value accounts have positive profit at or above the 90th percentile.
4. **Flag products.** Identify products at or above the 75th percentile of net sales with margins below the selected portfolio margin.
5. **Model a discount.** Apply one proposed rate to gross sales. Add the resulting change in net sales to profit while keeping volume, gross prices and costs fixed.

## Key Results

| Measure | Demo baseline | Uniform 10% discount |
| --- | ---: | ---: |
| Completed records | 12,775 | 12,775 |
| Net sales | 5,946,094.66 | 6,084,127.80 |
| Total profit | 849,717.32 | 987,750.46 |
| Profit margin | 14.29% | 16.23% |

Under those assumptions, simulated profit increases by **138,033.14** and margin rises by **1.94 percentage points**. A change in customer demand could alter both results.

## Technology Stack

| Layer | Tools |
| --- | --- |
| Data preparation | Python, pandas and NumPy |
| Financial analysis | Grouped totals, percentiles and sensitivity analysis in Python |
| Visualization | Plotly |
| Applications | Streamlit, CSS and Streamlit Community Cloud |

## Run Locally

Use Python 3.12 and Git. Run these commands in a fresh virtual environment.

```bash
git clone https://github.com/venkatasumanth987-ui/apl-logistics-dashboard.git
cd apl-logistics-dashboard
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed in the terminal, usually [localhost:8501](http://localhost:8501). Press **Ctrl+C** to stop the server.

## Repository Guide

| File or folder | Purpose |
| --- | --- |
| [reports](reports/) | Three-page research report with methods, results and references |
| [videos](videos/) | Project walkthrough and Unified Mentor internship reflection |
| [app.py](app.py) | Streamlit dashboard, filters and CSV exports |
| [calculations.py](calculations.py) | Margin, customer tiers and discount scenarios |
| [sample_data.py](sample_data.py) | Reproducible synthetic records |
| [verify.py](verify.py) | Financial and interface tests |
| [style.css](style.css) | Layout and styling |
| [requirements.txt](requirements.txt) | Pinned dependencies |

## Limitations and Next Steps

The case data lacks calendar dates and currency codes. Amounts use source units. **Export CSV** downloads matching records, while **Download table** saves a summary. Keep private extracts and exports out of public deployments.

Test discounts on comparable products before changing prices across the portfolio. Track sales volume, profit and delivery performance together.

---

**[B Venkata Sumanth](https://github.com/venkatasumanth987-ui)** · Unified Mentor internship · [Explore the EduPro project](https://github.com/venkatasumanth987-ui/EduPro)
