"""Run from the dashboard folder with python verify.py."""
from pathlib import Path
import pandas as pd
import numpy as np
from streamlit.testing.v1 import AppTest
from calculations import accounts, rollup, scenario, comparison

root=Path(__file__).resolve().parent
from sample_data import demo_records
file=root/'data/records.csv.gz'
data=pd.read_csv(file) if file.exists() else demo_records()
d=data[data.status=='COMPLETE']
customers=accounts(d)
assert len(customers)==d.customer.nunique()
np.testing.assert_allclose(d.gross-d.discount,d.net,atol=.011)
assert abs(customers.Profit.sum()-d.profit.sum())<.01
for k in ['market','country','region','product','customer','segment','category']:
    assert abs(rollup(d,k).Profit.sum()-d.profit.sum())<.001
assert np.isfinite(comparison(d)[1])
assert np.isnan(comparison(d[d.rate==0])[1])
assert abs(scenario(d,10)[1]-(d.profit.sum()+d.gross.sum()*.90-d.net.sum()))<.01
assert abs(scenario(d,0)[1]-scenario(d,25)[1]-d.gross.sum()*.25)<.01
app=AppTest.from_file(str(root/'app.py'),default_timeout=30).run()

def check():
    assert not app.exception, [e.message for e in app.exception]

def choose(key,value):
    app.selectbox(key='filter_'+key).select(value).run()
    check()

def visit(name):
    app.radio(key='nav').set_value(name).run()
    check()

check()
assert app.radio(key='nav').value=='Home'
for name in ['Data explorer','Overview','Customers','Products','Discounts']:
    assert app.button(key=f'home_{name}')
app.button(key='home_how').click().run()
check()
assert app.radio(key='nav').value=='Project'
visit('Home')
app.button(key='home_Overview').click().run()
check()
assert app.radio(key='nav').value=='Overview'
visit('Data explorer')
app.text_input(key='record_search').set_value('Europe').run()
check()
assert app.dataframe[0].value.market.eq('Europe').all()
visit('Project')
check()
visit('Customers')
app.text_input(key='search').set_value(str(customers.index.max())).run()
check()
assert len(app.dataframe[-1].value)==1
visit('Products')
assert len(app.dataframe[0].value)==d["product"].nunique()
visit('Discounts')
app.slider(key='target').set_value(25).run()
check()
assert app.metric[1].value==f'{scenario(d,25)[1]:,.2f}'
choose('market','Europe')
choose('segment','Consumer')
choose('category','Fishing')
assert len(app.selectbox(key='filter_product').options)==2
app.slider(key='filter_discount').set_range(0,0).run()
check()
assert len(app.info)>0
app.slider(key='filter_discount').set_range(8,8).run()
check()
assert 'No records' in app.info[0].value
app.button(key='reset_filters').click().run()
check()
assert app.selectbox(key='filter_market').value=='All markets'
choose('status','All statuses')
assert app.warning
visit('Overview')
assert app.dataframe[0].value.Records.sum()==len(data)
print('All financial, portfolio landing, methodology navigation, data explorer, project, filtering, reset and scenario checks passed.')
