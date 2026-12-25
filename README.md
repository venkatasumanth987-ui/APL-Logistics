# APL Logistics | Supply Chain Profitability Dashboard

[**Open the live dashboard ↗**](https://apl-logistics-dashboard-mq9jskoiatce2qsftidnxm.streamlit.app/) · [Explore the demo](#explore-the-demo) · [Run locally](#run-locally) · [How the metrics work](#how-the-metrics-work)

![Python](https://img.shields.io/badge/Python-3.12-306998?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.52.2-FF4B4B?logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/pandas-2.2.3-150458?logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-6.5.0-395C98?logo=plotly&logoColor=white)

**Which markets earn the most profit, and which keep the most profit per unit of sales?** This dashboard lets you compare both rankings, trace differences to products and customers, and test how a change in discounts could affect margins.

> [!NOTE]
> The public app generates **18,000 synthetic records** with a fixed random seed. All figures below come from that demo. The original case study used a separate dataset of 180,519 records. Customer IDs and transactions from that file stay out of the public repository.

## Explore the demo

The dashboard opens with order status set to `COMPLETE`. Choose **Reset filters** to return to these figures.

| Completed records | Customers | Net sales | Total profit | Profit margin |
| ---: | ---: | ---: | ---: | ---: |
| 12,775 | 2,393 | 5,946,094.66 | 849,717.32 | 14.29% |

### Three questions to try

1. **Does the most profitable market also have the highest margin?** In **Overview**, switch from **Profit** to **Margin %**. Europe leads in total profit at 273,479.18. Africa has the highest margin at 15.68%, just ahead of Europe at 15.61%.
2. **Which products deserve a pricing review?** In **Products**, choose **High sales, low margin**. Compare the flagged products with the category heatmap. Hover over each market to check how many records support its margin.
3. **What if every completed record received a 10% discount?** Reset the filters and open **Discounts**. The simulator estimates profit of **987,750.46** and a margin of **16.23%**. This assumes unchanged quantities, gross prices and costs. It does not predict how customers would respond.

## Dashboard views

| View | What you can do |
| --- | --- |
| **Overview** | Compare gross and net sales, profit and margin. Drill down from market to region or country and examine margin by shipping duration. |
| **Customers** | Compare the five highest and lowest customer profits, search by customer ID and review segment contributions. |
| **Products** | Explore category margins by market, compare product sales with margin and isolate loss-making products. |
| **Discounts** | Compare full-price and discounted records, explore margin by rate and test a proposed discount. |

The sidebar filters all four views by status, market, region, country, customer segment, category, product and recorded discount range. **Export CSV** downloads matching records. **Download table** saves the selected summary.
