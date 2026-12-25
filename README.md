# APL Logistics · Profitability dashboard

An interactive Streamlit project for exploring sales, customer profitability, product margins and discount scenarios. The public version generates **18,000 synthetic records** locally. Its numbers illustrate the dashboard and do not represent actual APL Logistics results.

## Run the dashboard

Use Python 3.12. From the repository root, run the following in a virtual environment.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

On Windows, double-click **Start_Windows.bat** to create a virtual environment and install dependencies. Open the local address printed in the terminal. Run `python verify.py` to check calculations, navigation, filters and the simulator.

## Explore the views

| View | What to explore |
| --- | --- |
| Overview | Rank markets by profit, net sales or margin. Drill into countries and regions. |
| Customers | Compare top and bottom accounts, view segment contributions and search by customer ID. |
| Products | Explore the category heatmap and identify high-sales products with below-average margins. |
| Discounts | Compare observed margins and test a proposed uniform discount at fixed costs and volume. |

The sidebar filters all views. The default status is COMPLETE. The simulator affects only scenario metrics. Export CSV downloads the current selection.

## Calculations

- Margin is total profit divided by total net sales after discounts. The overview also shows profit as a percentage of gross sales.
- High-value accounts have positive profit at or above the 90th percentile of all selected customers. Customer totals are rounded to cents before classification.
- The product review flags net sales at or above the 75th percentile with margin below the selected portfolio margin.
- The discount gap subtracts discounted margin from full-price margin in percentage points. Differences can reflect product mix. Simulated profit assumes demand and costs remain fixed.
- Counts refer to records. The source schema has no unique order ID, calendar date or currency code.

## Private local data

To use the original cleaned dashboard extract, copy the compressed file from the private dashboard package to `data/records.csv.gz` locally and restart Streamlit. The header switches from **Synthetic demo** to **Local dataset**. Keep the file compressed and private. The data folder is ignored by Git. Never deploy private records to a public app because users can download filtered records.

## Streamlit Community Cloud

Select this repository, branch `main`, entry point `app.py` and Python 3.12. The demo requires no credentials, uploaded data or API keys.
