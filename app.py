from pathlib import Path
from html import escape
import numpy as np
from base64 import b64encode
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from sample_data import demo_records
from calculations import rollup, accounts, scenario, comparison

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title='APL Logistics | Profitability',page_icon=':material/package_2:',layout='wide')
st.html('<style>'+ (ROOT/'style.css').read_text() +'</style>')
TEAL, BLUE, GOLD, VIOLET, RED = '#35d4bf','#74a8ff','#ffb05c','#b19afa','#ff797c'
INK, MUTED = '#edf5ff','#a7bad2'
icons = [
    'M3 6h18v13H3z M3 10h18 M7 15h3',
    'M3 18l7-7 4 4 7-9 M15 6h6v6',
    'M5 19L19 5 M9 7a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0 M20 17a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0',
    'M16 21v-2a5 5 0 0 0-5-5H7a5 5 0 0 0-5 5v2 M13 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0 M17 4a4 4 0 0 1 0 7 M18 15q4 1 4 6',
    'M3 6h5m4 0h9M3 18h9m4 0h5M8 3v6h4V3zM12 15v6h4v-6z']
ICON_COLORS=[BLUE,TEAL,VIOLET,GOLD,INK]
def svg_image(raw):
    encoded=b64encode(raw.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ').encode()).decode()
    return f'<img alt="" src="data:image/svg+xml;base64,{encoded}">'

def icon(i):
    return svg_image(f'<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="{ICON_COLORS[i]}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="{icons[i]}"/></svg>')

@st.cache_data
def load(stamp):
    if stamp is None:
        return demo_records()
    return pd.read_csv(ROOT/'data/records.csv.gz')

def compact(v):
    if abs(v)>=1e6: return f'{v/1e6:,.2f}M'
    if abs(v)>=1e4: return f'{v/1e3:,.1f}K'
    return f'{v:,.2f}'

def panel(title, hint=''):
    st.html(f'<div class="panel">{escape(title)}</div><div class="hint">{escape(hint)}</div>')

def cards(items):
    s=''
    for i, (name,value,hint) in enumerate(items):
        color=[BLUE,TEAL,VIOLET,GOLD][i]
        s+=f'<div class="kpi"><div class="tag"><span class="icon" style="color:{color};background:{color}15">{icon(i)}</span>{name}</div><strong>{value}</strong><small>{hint}</small></div>'
    st.html('<div class="cards">'+s+'</div>')

def chart(f,h=280,margin=None):
    f.update_layout(height=h,margin=margin or dict(t=10,b=10,l=8,r=12),
        template='plotly_dark',font=dict(family='Arial, sans-serif',size=13,color=MUTED),
        hoverlabel=dict(bgcolor='#192a40',font_size=13,font_color=INK),
        paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',showlegend=False)
    f.update_xaxes(gridcolor='#23354b',automargin=True,zerolinecolor='#425871')
    f.update_yaxes(gridcolor='#23354b',automargin=True,zerolinecolor='#425871')
    st.plotly_chart(f,theme=None,width='stretch',config={'displayModeBar':False,'scrollZoom':False})

def bars(t,metric='Profit',height=270,color=TEAL):
    t=t.sort_values(metric)
    x=t[metric]
    fmt='%' if metric=='Margin' else ''
    labels=[compact(v)+fmt for v in x]
    fig=go.Figure(go.Bar(y=t.index.astype(str).tolist(),x=x,orientation='h',
        marker_color=[RED if v<0 else (color if v==x.max() or metric=='Profit' and t.index.name!='market' else '#377e94') for v in x],marker_cornerradius=5,
        text=labels,textposition='outside',cliponaxis=False,textfont_color=INK,
        hovertemplate='%{y}<br>'+metric+'   %{x:,.2f}'+fmt+'<extra></extra>'))
    span=max(abs(x).max(),.01)
    fig.update_layout(bargap=.5)
    fig.update_xaxes(range=[min(0,x.min()-span*.28) if x.min()<0 else 0,max(0,x.max()+span*.28) if x.max()>0 else 0.01],
                     ticksuffix=fmt,nticks=5)
    fig.update_yaxes(type='category',showgrid=False,ticks='outside',tickcolor='rgba(0,0,0,0)',ticklen=9)
    chart(fig,height)

def table(t,name,limit=8):
    tbl=t.reset_index()
    tbl.columns=[str(c).capitalize() for c in tbl.columns]
    tbl=tbl.rename(columns={'Net':'Net sales','Margin':'Margin %','Contribution':'Profit share %','Gross':'Gross sales','Rate':'Discount %'})
    cols={k:st.column_config.NumberColumn(format='localized') for k in tbl.select_dtypes('float')}
    st.dataframe(tbl.round(2),hide_index=True,width='stretch',column_config=cols,
                 height=38+35*min(limit,len(tbl)))
    st.download_button('Download table',tbl.round(4).to_csv(index=False).encode('utf-8-sig'),name+'.csv',
                       'text/csv',key=name,icon=':material/download:',type='tertiary')

def reset():
    for k in list(st.session_state):
        if k.startswith('filter_') or k in ('search','target','watch'):
            del st.session_state[k]

dataset=ROOT/'data/records.csv.gz'
is_demo=not dataset.is_file()
source=load(None if is_demo else dataset.stat().st_mtime_ns)
mode='Synthetic demo' if is_demo else 'Local dataset'
with st.sidebar:
    st.html("""<div class="brand">"""+svg_image('''<svg width="38" height="38" viewBox="0 0 40 40"><rect width="40" height="40" rx="11" fill="#087f73"/><path fill="white" d="M7 14l13-7 13 7-13 7z"/><path fill="#8de4ce" d="M7 17l12 6v11L7 27z"/><path fill="#d4fafa" d="M33 17l-12 6v11l12-7z"/></svg>''')+"""APL Logistics</div>""")
    st.html(f'<div class="filterTitle">{icon(4)} Filters</div>')
    statuses=['COMPLETE','All statuses']+sorted(set(source.status)-{'COMPLETE'})
    status=st.selectbox('Order status',statuses,key='filter_status',
        format_func=lambda x:x.replace('_',' ').capitalize())
    d=source if status=='All statuses' else source[source.status==status]
    for key,name,default in [('market','Market','All markets'),('region','Region','All regions'),
                             ('country','Country','All countries'),('segment','Customer segment','All segments'),
                             ('category','Category','All categories'),('product','Product','All products')]:
        options=[default]+sorted(d[key].unique())
        k='filter_'+key
        if st.session_state.get(k,default) not in options: del st.session_state[k]
        value=st.selectbox(name,options,key=k)
        if value!=default: d=d[d[key]==value]
    lo,hi=st.slider('Discount rate',0,25,(0,25),format='%d%%',key='filter_discount')
    d=d[d.rate.between(lo/100,hi/100)]
    st.button('Reset filters',on_click=reset,icon=':material/restart_alt:',width='stretch')




def harbor():
    containers = ''.join(
        f'<rect x="{110+col*34}" y="{88-row*14}" width="32" height="12" rx="1" fill="{shade}"/><rect x="{110+col*34}" y="{88-row*14}" width="32" height="12" fill="url(#rib)"/>'
        for col, stack in enumerate(['ta','bat','ttb','ab','btt','ta','bt','a'])
        for row,code in enumerate(stack)
        for shade in [dict(t='#1c939c',b='#3771a0',a='#f39952')[code]])
    return svg_image(f"""<svg viewBox="0 0 500 150" width="500" height="150">
    <defs><pattern id="rib" width="4" height="4" patternUnits="userSpaceOnUse"><path d="M1 0V4" stroke="#071a32" stroke-opacity=".24"/></pattern></defs>
    <circle cx="350" cy="79" r="59" fill="#f6a766"/>
    <path fill="#1b4d65" d="M0 120v-11h30V88h19v11h17V79h18v24h286V88h25V63h13v26h23V73h19v28h50v19Z"/>
    <g stroke="#316c80" fill="none" stroke-width="3"><path d="M401 111l18-85 21 85M360 44h128L419 25l-59 19M452 110l12-59 16 59M421 64h79"/><path d="M373 44v27m7-27v27" stroke-width="1"/></g>
    <path fill="#85b9c5" d="M66 105V65h-5V54h45v11h-5v40z"/><path stroke="#90c7cd" stroke-width="2" d="M82 54V30m-9 10h18m-4 14V43"/>
    <path stroke="#0e3652" stroke-width="5" stroke-dasharray="6 2" d="M65 60h39M71 73h26M71 83h26"/>
    {containers}
    <path fill="#071526" d="M33 97h77l12 5h211l18-9h66l-36 36H56z"/>
    <path fill="#e57846" d="M49 118h343l-11 11H56z"/>
    <path stroke="#a4dae3" stroke-width="2" stroke-dasharray="4 6" d="M354 103h34"/>
    <path d="M0 127h500v23H0z" fill="#124155"/>
    <path stroke="#58b3ba" stroke-width="2" opacity=".65" d="M8 127h100m221 0h139M90 136h98m34-4h69m-12 10h81m46-7h92M44 144h89"/>
    <path stroke="#f1ab6b" stroke-width="2" d="M317 132h70m-80 4h50m-20 7h37"/></svg>""")

scope=status.replace('_',' ').capitalize()
markets=d.market.nunique()
st.html(f"""<div class="mast"><div class="ship">{harbor()}</div>
<div class="copy"><div class="source">APL Logistics · {mode}</div>
<h1>Profitability dashboard</h1>
<div class="context">{len(d):,} records · {escape(scope)} &nbsp; / &nbsp; {markets} market{'s' if markets!=1 else ''} &nbsp; / &nbsp; {d['product'].nunique()} products</div></div></div>""")
with st.sidebar:
    st.download_button('Export CSV',lambda:d.to_csv(index=False).encode('utf-8-sig'),'synthetic_demo.csv' if is_demo else 'APL_filtered.csv','text/csv',
                       icon=':material/download:',type='primary',disabled=d.empty,width='stretch')
    st.link_button('Research paper ↗', 'https://doi.org/10.5281/zenodo.25630571',width='stretch')
pages={'Overview':'space_dashboard','Customers':'group','Products':'inventory_2','Discounts':'sell'}
page=st.radio('Dashboard section',list(pages),format_func=lambda x:f':material/{pages[x]}: {x}',
              horizontal=True,label_visibility='collapsed',key='nav')
if d.empty:
    st.info('No records match this discount range. Widen the range or reset filters.')
    st.stop()
if status!='COMPLETE':
    st.warning('This selection includes other statuses. Figures may include canceled or suspected fraud records.' if status=='All statuses' else 'This status is outside the completed cohort. Treat totals as recorded values only.')
gross,net,profit=d[['gross','net','profit']].sum()
margin=100*profit/net
cust=accounts(d)
seg=rollup(d,'segment')
cards([('Net sales',compact(net),f'{compact(gross)} gross sales'),
       ('Total profit',compact(profit),f'{profit/len(d):,.2f} per record'),
       ('Profit margin',f'{margin:.2f}%',f'{100*profit/gross:.2f}% of gross sales'),
       ('Customers',f'{len(cust):,}',f'{(cust.Profit<0).sum():,} with a net loss')])

if page=='Overview':
    l,r=st.columns([1.6,1])
    with l,st.container(border=True):
        metric=st.session_state.get('measure') or 'Profit'
        ranking=rollup(d,'market').sort_values(metric,ascending=False)
        lead=ranking.index[0]
        panel('Market performance',f"{lead} leads at {ranking.iloc[0][metric]:,.2f}{'%' if metric=='Margin' else ''}" if len(ranking)>1 else str(lead))
        metric=st.radio('Measure',['Profit','Net','Margin'],format_func=lambda m:{'Net':'Net sales','Margin':'Margin %'}.get(m,m),horizontal=True,key='measure',label_visibility='collapsed') or 'Profit'
        bars(ranking,metric,250)
    with r,st.container(border=True):
        panel('Customer segments','Share of net sales')
        seg=seg.sort_values('Net',ascending=False)
        colors=[{'Consumer':TEAL,'Corporate':BLUE,'Home Office':GOLD}.get(k,VIOLET) for k in seg.index]
        fig=go.Figure(go.Pie(labels=seg.index,values=seg.Net,hole=.73,sort=False,direction='clockwise',
            marker=dict(colors=colors,line=dict(color='#101d2e',width=3)),textinfo='none',
            hovertemplate='%{label}<br>%{value:,.2f} · %{percent}<extra></extra>'))
        fig.add_annotation(x=.5,y=.5,text=f'<b>{compact(net)}</b><br><span style="font-size:12px">Net sales</span>',font_size=18,font_color=INK,showarrow=False)
        chart(fig,193,dict(t=2,b=3,l=0,r=0))
        st.html(''.join(f'<div class="key"><span><i style="background:{color}"></i>{escape(label)}</span><b>{100*v/net:.1f}%</b></div>' for color,(label,v) in zip(colors,seg.Net.items())))
    with st.container(border=True):
        panel('Geographic performance','Compare sales and profit across destinations')
        geo=st.radio('Group by',['Market','Region','Country'],horizontal=True,label_visibility='collapsed')
        table(rollup(d,geo.lower()),'geography')
    with st.container(border=True):
        panel('Margin by shipping duration','Grouped by actual shipping days. Calendar dates are unavailable.')
        days=rollup(d,'days').sort_index()
        f=go.Figure(go.Scatter(x=days.index,y=days.Margin,mode='lines+markers',line_color=TEAL,customdata=days.Records,
            hovertemplate='%{x} days · %{y:.2f}%<br>%{customdata:,} records<extra></extra>'))
        f.update_xaxes(title='Shipping days',dtick=1)
        f.update_yaxes(ticksuffix='%')
        chart(f,240)

elif page=='Customers':
    high=cust[cust.Tier=='High value']
    losses=cust[cust.Tier=='Loss']
    st.info(f'{len(high):,} high-value customers generated {high.Profit.sum():,.2f} in profit. '
            f'Loss-making accounts together contributed {losses.Profit.sum():,.2f}.')
    a,b=st.columns(2)
    for side,title,t in [(a,'Highest customer profit',cust.head(5)),(b,'Lowest customer profit',cust.tail(5))]:
        with side,st.container(border=True):
            panel(title,'Customer ID · up to five accounts')
            bars(t)
    with st.container(border=True):
        panel('Segment contribution','Sales and profit by customer segment')
        segments=seg.copy()
        segments['Contribution']=100*segments.Profit/profit if profit>.001 else np.nan
        table(segments,'segments')
    with st.container(border=True):
        panel('Customer directory','High value means positive profit at or above the 90th percentile in the current selection. Profit shares require positive total profit.')
        a,b=st.columns(2)
        tier=a.selectbox('Value tier',['All tiers','High value','Core','Loss'])
        query=b.text_input('Find customer ID',key='search',placeholder='Enter an ID or part of it').strip()
        selected=cust if tier=='All tiers' else cust[cust.Tier==tier]
        selected=selected[selected.index.astype(str).str.contains(query,regex=False)]
        if selected.empty:
            st.info('No matching accounts. Try a different ID or tier.')
        else:
            table(selected,'customers',12)

elif page=='Products':
    prod=rollup(d,'product')
    cat=rollup(d,'category')
    watch=(prod.Net>=prod.Net.quantile(.75))&(prod.Margin<margin)
    st.info(f'{len(prod)} products across {len(cat)} categories. {(prod.Profit<0).sum()} products and '
            f'{(cat.Profit<0).sum()} categories lost money. {watch.sum()} products combine high sales with a below-average margin.')
    with st.container(border=True):
        panel('Category margin by market','Up to 12 categories with the most net sales. Blank cells have no records. Hover for sample sizes.')
        grid=rollup(d,['category','market'])
        chosen=cat.nlargest(12,'Net').index
        mat=grid.Margin.unstack().loc[chosen]
        counts=grid.Records.unstack().loc[chosen]
        bound=max(1,abs(mat).max().max())
        f=go.Figure(go.Heatmap(x=mat.columns,y=mat.index,z=mat.values,customdata=counts.values,
            text=mat.map(lambda v: '' if pd.isna(v) else f'{v:.1f}%').values,texttemplate='%{text}',textfont=dict(color='#fff'),xgap=3,ygap=3,hoverongaps=False,
            colorscale=[[0,'#a13b50'],[.5,'#1b2c42'],[1,'#08756d']],zmin=-bound,zmax=bound,
            showscale=False,hovertemplate='%{y} · %{x}<br>Margin %{z:.2f}%<br>%{customdata:,} records<extra></extra>'))
        f.update_yaxes(autorange='reversed',showgrid=False)
        f.update_xaxes(side='top',showgrid=False)
        chart(f,max(180,len(mat)*35+50))
    with st.container(border=True):
        panel('Sales and margin by product','Each dot represents a product. The dashed line shows the selected portfolio margin.')
        f=go.Figure(go.Scatter(x=prod.Net,y=prod.Margin,text=prod.index,customdata=prod.Profit,mode='markers',
            marker=dict(size=12,color=np.where(prod.Profit<0,RED,np.where(watch,GOLD,TEAL)),opacity=.84),
            hovertemplate='%{text}<br>Net sales %{x:,.2f}<br>Profit %{customdata:,.2f}<br>Margin %{y:.2f}%<extra></extra>'))
        f.add_hline(y=margin,line_dash='dash',line_color=MUTED)
        f.update_xaxes(type='log',title='Net sales · logarithmic scale')
        f.update_yaxes(ticksuffix='%')
        chart(f,330)
        st.caption('Red indicates losses. Amber marks other high-sales products below the portfolio margin.')
    with st.container(border=True):
        panel('Product and category detail','High sales means net sales at or above the product 75th percentile.')
        group=st.radio('Show',['Products','Categories','High sales, low margin','Loss-making products'],horizontal=True)
        view={'Products':prod,'Categories':cat,'High sales, low margin':prod[watch],'Loss-making products':prod[prod.Profit<0]}[group]
        if view.empty: st.info('No matching products in this selection.')
        else: table(view,'product_detail',12)

else:
    compare,gap,impact=comparison(d)
    with st.container(border=True):
        panel('Discount simulator','Replace each selected discount with one rate. Gross prices, volume and costs stay fixed. Actual figures above stay unchanged.')
        pct=st.slider('Proposed discount',0,50,10,format='%d%%',key='target')
        new_net,new_profit,new_margin,delta=scenario(d,pct)
        a,b,c=st.columns(3)
        a.metric('Simulated net sales',f'{new_net:,.2f}',delta=f'{delta:+,.2f}')
        b.metric('Simulated profit',f'{new_profit:,.2f}',delta=f'{delta:+,.2f}')
        c.metric('Simulated margin',f'{new_margin:.2f}%',delta=f'{new_margin-margin:+.2f} pp')
        breakeven=100*(gross-net+profit)/gross
        st.caption((f'Estimated break-even discount is {breakeven:.2f}%.' if breakeven>=0 else 'The selected records would still lose money at full price.')+
                   ' Changes compare the scenario with observed results. Customer demand may change with price.')
    with st.container(border=True):
        panel('Observed margin by discount rate','Each point is a recorded rate. The source rounds some rates. Hover to check the number of records.')
        rates=rollup(d,'rate').sort_index()
        rates.index=(100*rates.index).round(2)
        f=go.Figure(go.Scatter(x=rates.index,y=rates.Margin,customdata=rates.Records,line_color=TEAL,
            mode='lines+markers',marker_size=9,
            hovertemplate='Discount %{x}%<br>Margin %{y:.2f}%<br>%{customdata:,} records<extra></extra>'))
        if 0 in rates.index:
            f.add_hline(y=rates.loc[0,'Margin'],line_color=BLUE,line_dash='dot')
        f.update_xaxes(title='Recorded discount',ticksuffix='%')
        f.update_yaxes(title='Profit margin',ticksuffix='%')
        chart(f,290)
        st.caption('The blue dotted reference appears when full-price records are available. Differences may reflect product and customer mix.')
        table(rates,'discount_rates',5)
    with st.container(border=True):
        panel('Full price vs. discounted','Margin gap equals full-price margin minus discounted margin.')
        if np.isfinite(gap):
            st.write(f'Margin gap **{gap:+.2f} percentage points**. '+
                (f'Relative margin reduction **{impact:+.2f}%**.' if np.isfinite(impact) else 'Relative reduction requires a positive full-price margin.'))
        else:
            st.info('Include both 0% and positive discounts to calculate the margin gap.')
        table(compare.dropna().rename_axis('Pricing'),'pricing')

with st.expander('Data source and calculations'):
    st.markdown(f"""
**{mode}** · {len(source):,} source records. The default scope includes only COMPLETE records.
The file lacks unique order IDs, dates and currency codes. Monetary figures use the original units.

- Gross sales use Sales. Net sales use Order Item Total after discounts.
- Profit uses Order Profit Per Order once per row. We round customer totals to cents before classifying losses.
- Profit margin is total profit divided by net sales. The smaller gross-basis percentage uses gross sales.
- The slider in the sidebar filters recorded rates. The simulator changes only the scenario.
- Export CSV includes filtered records with customer IDs. Keep exports private.
    """)
