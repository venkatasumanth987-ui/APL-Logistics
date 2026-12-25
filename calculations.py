"""Financial measures for the selected records. All rates in the file are fractions."""
import pandas as pd
import numpy as np


def rollup(data, key):
    result = data.groupby(key, observed=True).agg(
        Records=('net','size'), Gross=('gross','sum'), Net=('net','sum'),
        Profit=('profit','sum'), Units=('units','sum'))
    result['Profit'] = result.Profit.round(2)
    result['Margin'] = result.Profit / result.Net * 100
    return result.sort_values('Profit', ascending=False)


def accounts(data):
    t = rollup(data,'customer')
    total = t.Profit.sum()
    t['Contribution'] = 100*t.Profit/total if total > .001 else np.nan
    t['Tier'] = np.select([t.Profit<0, (t.Profit>0)&(t.Profit>=t.Profit.quantile(.90))],
                          ['Loss','High value'], default='Core')
    return t


def scenario(data, pct):
    # Each extra unit of discount reduces both net sales and profit by one.
    net = data.gross.sum() * (1 - pct / 100)
    change = net - data.net.sum()
    profit = data.profit.sum() + change
    return net, profit, 100 * profit / net, change


def comparison(data):
    group = np.where(data.rate.eq(0), 'Full price', 'Discounted')
    t = rollup(data,group).reindex(['Full price','Discounted'])
    full, discounted = t.Margin
    gap = full - discounted
    return t, gap, (100*gap/full if full>0 else np.nan)
