# APL Logistics | Supply Chain Profitability Dashboard

**Which markets generate the most profit, and which retain the most per sale?** Compare both rankings, identify products with thin margins and test how a new discount could change profit.

[![Live Demo](https://img.shields.io/badge/Live_Demo-26354F?style=for-the-badge&logo=streamlit&logoColor=white)](https://apl-logistics-dashboard-mq9jskoiatce2qsftidnxm.streamlit.app/)
[![Read Paper](https://img.shields.io/badge/Read_Paper-12645B?style=for-the-badge&logo=readthedocs&logoColor=white)](reports/APL_Logistics_IEEE_Research_Paper.pdf)
[![View on Zenodo](https://img.shields.io/badge/View_on_Zenodo-1565A7?style=for-the-badge&logo=zenodo&logoColor=white)](https://zenodo.org/records/25630571)
[![Project Video](https://img.shields.io/badge/Project_Video-CC0000?style=for-the-badge&logo=youtube&logoColor=white)](https://youtu.be/9iERgiap0kI)
[![Internship Video](https://img.shields.io/badge/Internship_Video-26354F?style=for-the-badge&logo=youtube&logoColor=white)](https://youtu.be/OoByWaLL6MQ)

[![APL Logistics dashboard with market filters and the synthetic dataset summary](https://github.com/user-attachments/assets/4e57c6bd-94ef-4e9c-a5ee-2c8037919912)](https://apl-logistics-dashboard-mq9jskoiatce2qsftidnxm.streamlit.app/)

## Research paper

**[Customer Profitability and Discount Margin Analysis: An APL Logistics Case Study](reports/APL_Logistics_IEEE_Research_Paper.pdf)**  
Boddapati Venkata Sumanth [DOI 10.5281/zenodo.25630571](https://doi.org/10.5281/zenodo.25630571)

Across 59,491 completed records, the full-price margin exceeded the discounted margin by **1.16 percentage points**. With the same product and market weights, the gap narrowed to **0.87 points**. The comparison cannot establish how changing discounts would affect profit.

> [!NOTE]
> The project video covers the original case study of **180,519 records**. The public dashboard generates **18,000 synthetic records** with a fixed seed. The tables and examples below use the demo so you can reproduce them without private customer data.

## 🎥 Video Walkthroughs

[![Watch the project video](https://img.shields.io/badge/APL_Logistics-Project_Video-CC0000?style=for-the-badge&logo=youtube&logoColor=white)](https://youtu.be/9iERgiap0kI)
[![Watch the internship video](https://img.shields.io/badge/Unified_Mentor-Internship_Experience-26354F?style=for-the-badge&logo=youtube&logoColor=white)](https://youtu.be/OoByWaLL6MQ)

- **Project** · [Supply chain and profitability analytics](https://youtu.be/9iERgiap0kI) · [Download MP4 (1 min)](videos/APL_Logistics.mp4?raw=true)
- **Internship** · [Lessons from both projects at Unified Mentor](https://youtu.be/OoByWaLL6MQ) · [Download MP4 (1 min)](videos/Internship.mp4?raw=true)

## About the Project

High sales can hide weak margins. This Unified Mentor project compares customers, products and markets to identify where a pricing review could have the greatest effect. A simulator lets you test a proposed discount without changing the recorded figures.

The app opens on an animated logistics landing page with the full synthetic dataset footprint. Select **Explore dashboard** to start analyzing **COMPLETE** records. Open **Filters** in the upper-left corner to narrow the selection by location, customer segment, category, product or recorded discount. Active filter chips and the coverage indicator show the selected population. Choose **Reset filters** to reproduce the figures below. Use **Hide** to close the sidebar and expand the dashboard to the full available screen width.

## Synthetic demo at a glance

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
| Home | Explore the dataset footprint, five interactive methodology cards, research outcomes, technology stack and resource links. |
| Overview | Switch between profit, net sales and margin. Explore regions, countries, shipping duration and calculated portfolio insights. |
| Data explorer | Search within the selected records, choose fields and export matching records. |
| Customers | Compare the five highest and lowest customer profits, search by ID and view the animated customer-tier distribution and segment contributions. |
| Products | Explore the category heatmap, compare sales with margin and isolate products with losses. |
| Discounts | Compare full-price and discounted records, test a proposed discount and explore the modeled profit sensitivity curve. |
| Project | Review the analysis workflow, research findings, limitations, interactive technology cards, publication and video links, and reproducibility steps. |

The ocean-green and amber interface includes responsive layouts, full-width sidebar reflow, an animated harbor illustration, chart entrance effects and hover feedback. Twelve expandable technology cards explain the actual tools used. Animations respect the device's reduced-motion preference.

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

## Discount scenario on synthetic data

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

Use Python 3.12 and Git. Run the commands below in a fresh virtual environment.

```bash
git clone https://github.com/venkatasumanth987-ui/apl-logistics.git
cd apl-logistics
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed in the terminal, usually [localhost:8501](http://localhost:8501). Press **Ctrl+C** to stop the server.

### Verify the dashboard

Run `python verify.py` from the project folder to check the financial calculations, landing-page navigation, record search, project page, filters, reset button and discount simulator.

## Repository Guide

| File or folder | Purpose |
| --- | --- |
| [reports](reports/) | Three-page research report with methods, results and references |
| [videos](videos/) | Project walkthrough and Unified Mentor internship reflection |
| [app.py](app.py) | Streamlit landing page, analysis views, filters, research overview and CSV exports |
| [calculations.py](calculations.py) | Margin, customer tiers and discount scenarios |
| [sample_data.py](sample_data.py) | Reproducible synthetic records |
| [verify.py](verify.py) | Financial and interface tests |
| [style.css](style.css) | Responsive layout, sidebar reflow, dark theme and animation styles |
| [assets/logos](assets/logos/) | Technology logos shared with the EduPro portfolio |
| [requirements.txt](requirements.txt) | Pinned dependencies |

## Limitations and Next Steps

The case data lacks calendar dates and currency codes. Amounts use source units. **Export CSV** downloads matching records, while **Download table** saves a summary. Keep private extracts and exports out of public deployments.

Test discounts on comparable products before changing prices across the portfolio. Track sales volume, profit and delivery performance together.

---

**[Boddapati Venkata Sumanth](https://github.com/venkatasumanth987-ui)** · Unified Mentor internship · [Explore the EduPro project](https://github.com/venkatasumanth987-ui/EduPro)
