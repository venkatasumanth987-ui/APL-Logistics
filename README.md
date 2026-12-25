# APL Logistics | Supply Chain Profitability Dashboard

This Unified Mentor project explores supply chain profitability by market, product and customer. The dashboard lets you compare sales, profit and margin, then estimate how a different discount would affect the same orders.

[![Live Demo](https://img.shields.io/badge/Live_Demo-26354F?style=for-the-badge&logo=streamlit&logoColor=white)](https://apl-logistics-dashboard-mq9jskoiatce2qsftidnxm.streamlit.app/)
[![Read Paper](https://img.shields.io/badge/Read_Paper-12645B?style=for-the-badge&logo=readthedocs&logoColor=white)](reports/APL_Logistics_IEEE_Research_Paper.pdf)
[![View on Zenodo](https://img.shields.io/badge/View_on_Zenodo-1565A7?style=for-the-badge&logo=zenodo&logoColor=white)](https://zenodo.org/records/25630571)
[![Project Video](https://img.shields.io/badge/Project_Video-CC0000?style=for-the-badge&logo=youtube&logoColor=white)](https://youtu.be/9iERgiap0kI)
[![Internship Video](https://img.shields.io/badge/Internship_Video-26354F?style=for-the-badge&logo=youtube&logoColor=white)](https://youtu.be/OoByWaLL6MQ)

[![APL Logistics dashboard with market filters and the synthetic dataset summary](https://github.com/user-attachments/assets/4e57c6bd-94ef-4e9c-a5ee-2c8037919912)](https://apl-logistics-dashboard-mq9jskoiatce2qsftidnxm.streamlit.app/)

## The problem

The market that earns the most profit may keep a smaller share of each sale. Comparing total profit with margin helps separate the effect of sales volume from the return per unit of revenue. The public demo generates 18,000 synthetic records and uses 12,775 completed records for the baseline.

## How it works

### 1. Compare markets

Reset the filters and switch Overview from Profit to Margin. Europe leads in profit at **273,479.18**. Africa leads in margin by just 0.07 percentage points. The dashboard divides total profit by total net sales, so larger sales carry more weight.

![Profitability dashboard](./docs/readme/profitability-dashboard.png)

### 2. Test a uniform discount

In Discounts, set the proposed rate to 10%. This replaces the recorded discounts across the selection. It can raise profit because some existing discounts are larger. The model holds sales volume, gross prices and costs fixed.

![Discount scenario analysis](./docs/readme/discount-scenario-analysis.png)

## Languages and tools

| Tool | Role |
| --- | --- |
| Python, pandas and NumPy | Generate sample records, filter orders and calculate margins. |
| Plotly | Plot product performance and discount sensitivity. |
| Streamlit and CSS | Display interactive filters, tables and CSV exports. |

## Project structure

```text
apl-logistics/
â”œâ”€â”€ app.py             Dashboard views and filters
â”œâ”€â”€ sample_data.py     Reproducible synthetic orders
â”œâ”€â”€ calculations.py    Profit, tiers and discount scenarios
â”œâ”€â”€ verify.py          Calculation and interface checks
â”œâ”€â”€ reports/           Research paper
â””â”€â”€ videos/            Project and internship recordings
```

## Run locally

Use Python 3.12 in a fresh virtual environment. Run `python verify.py` separately to check the calculations.

```bash
git clone https://github.com/venkatasumanth987-ui/apl-logistics.git
cd apl-logistics
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Notes and resources

The [original study](https://doi.org/10.5281/zenodo.25630571) covers 180,519 records. Among 59,491 completed records, the full-price margin advantage fell from 1.16 to 0.87 percentage points after matching product and market weights. This comparison cannot predict how customers would respond to a price change.

Download the [project video](videos/APL_Logistics.mp4?raw=true) or [internship reflection](videos/Internship.mp4?raw=true).

## About the author

**[B Venkata Sumanth](https://github.com/venkatasumanth987-ui)**

I work on data analytics, machine learning and web applications. I enjoy turning a practical question into a project that others can run, explore and learn from.
