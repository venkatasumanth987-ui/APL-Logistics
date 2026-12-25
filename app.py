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
st.set_page_config(page_title='APL Logistics | Supply Chain Intelligence',page_icon=':material/package_2:',layout='wide',initial_sidebar_state='collapsed')
st.html('<style>'+ (ROOT/'style.css').read_text() +'</style>')
TEAL, BLUE, GOLD, VIOLET, RED = '#4bd9bd','#75b7e7','#f3bd76','#b7a4df','#ff8880'
INK, MUTED = '#edf7f5','#afc5c7'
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
        s+=f'<div class="kpi" style="--accent:{color};--delay:{i*65}ms"><div class="tag"><span class="icon" style="color:{color};background:{color}20">{icon(i)}</span>{name}</div><strong>{value}</strong><small>{hint}</small></div>'
    st.html('<div class="cards">'+s+'</div>')

def chart(f,h=280,margin=None):
    f.update_layout(height=h,margin=margin or dict(t=10,b=10,l=8,r=12),
        template='plotly_dark',font=dict(family='Arial, sans-serif',size=13,color=MUTED),
        transition=dict(duration=350,easing='cubic-in-out'),hoverlabel=dict(bgcolor='#1b363d',font_size=13,font_color=INK),
        paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',showlegend=False)
    f.update_xaxes(gridcolor='#264047',automargin=True,zerolinecolor='#496065')
    f.update_yaxes(gridcolor='#264047',automargin=True,zerolinecolor='#496065')
    st.plotly_chart(f,theme=None,width='stretch',config={'displayModeBar':False,'scrollZoom':False})

def bars(t,metric='Profit',height=270,color=TEAL):
    t=t.sort_values(metric)
    x=t[metric]
    fmt='%' if metric=='Margin' else ''
    labels=[compact(v)+fmt for v in x]
    fig=go.Figure(go.Bar(y=t.index.astype(str).tolist(),x=x,orientation='h',
        marker_color=[RED if v<0 else (color if v==x.max() or metric=='Profit' and t.index.name!='market' else '#377f82') for v in x],marker_cornerradius=5,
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
        if k.startswith('filter_') or k in ('search','target','watch','record_search'):
            del st.session_state[k]

dataset=ROOT/'data/records.csv.gz'
is_demo=not dataset.is_file()
source=load(None if is_demo else dataset.stat().st_mtime_ns)
mode='Synthetic demo' if is_demo else 'Local dataset'
with st.sidebar:
    st.html("""<div class="brand">"""+svg_image('''<svg width="38" height="38" viewBox="0 0 40 40"><rect width="40" height="40" rx="11" fill="#087f73"/><path fill="white" d="M7 14l13-7 13 7-13 7z"/><path fill="#8de4ce" d="M7 17l12 6v11L7 27z"/><path fill="#d4fafa" d="M33 17l-12 6v11l12-7z"/></svg>''')+"""APL Logistics</div>""")
    st.html(f'<div class="filterTitle">{icon(4)} Analysis filters</div>')
    active_filters=[]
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
        if value!=default:
            active_filters.append(f'{name}: {value}')
            d=d[d[key]==value]
    lo,hi=st.slider('Discount rate',0,25,(0,25),format='%d%%',key='filter_discount')
    d=d[d.rate.between(lo/100,hi/100)]
    if (lo,hi)!=(0,25): active_filters.append(f'Discount: {lo}–{hi}%')
    if status!='COMPLETE': active_filters.insert(0,'Status: '+status.replace('_',' ').title())
    st.button('Reset filters',on_click=reset,icon=':material/restart_alt:',width='stretch',key='reset_filters')
    st.progress(len(d)/max(1,len(source)),text=f'{len(d):,} of {len(source):,} records selected')




def harbor():
    containers = ''.join(
        f'<rect x="{110+col*34}" y="{88-row*14}" width="32" height="12" rx="1" fill="{shade}"/><rect x="{110+col*34}" y="{88-row*14}" width="32" height="12" fill="url(#rib)"/>'
        for col, stack in enumerate(['ta','bat','ttb','ab','btt','ta','bt','a'])
        for row,code in enumerate(stack)
        for shade in [dict(t='#1c939c',b='#3771a0',a='#f39952')[code]])
    return svg_image(f"""<svg viewBox="0 0 500 150" width="500" height="150">
    <style>
    .vessel {{ animation: sail 6s ease-in-out infinite; transform-origin: 250px 115px; }}
    .water {{ animation: drift 4.5s ease-in-out infinite alternate; }}
    .sun {{ animation: warm 6s ease-in-out infinite; }}
    .route {{ animation: route-progress 14s linear infinite; }}
    @keyframes sail {{ 0%,100% {{transform:translate(0,0) rotate(-.17deg)}} 50% {{transform:translate(0,-2.8px) rotate(.17deg)}} }}
    @keyframes drift {{ from {{transform:translateX(-8px);opacity:.5}} to {{transform:translateX(9px);opacity:.95}} }}
    @keyframes warm {{ 0%,100% {{opacity:.8}} 50% {{opacity:1}} }}
    @keyframes route-progress {{to {{stroke-dashoffset:-84}}}}
    @media(prefers-reduced-motion:reduce) {{ .vessel,.water,.sun,.route {{animation:none!important}} }}
    </style>
    <defs><pattern id="rib" width="4" height="4" patternUnits="userSpaceOnUse"><path d="M1 0V4" stroke="#071a32" stroke-opacity=".24"/></pattern></defs>
    <circle class="sun" cx="350" cy="79" r="59" fill="#f3bd76"/>
    <path class="route" d="M18 75Q139 -24 279 16T484 33" fill="none" stroke="#8de2cc" stroke-width="1.3" opacity=".72" stroke-dasharray="3 9" stroke-linecap="round"/>
    <g fill="#a6e8da" opacity=".8"><circle cx="18" cy="75" r="2.8"/><circle cx="484" cy="33" r="2.8"/></g>
    <path fill="#26535c" d="M0 120v-11h30V88h19v11h17V79h18v24h286V88h25V63h13v26h23V73h19v28h50v19Z"/>
    <g stroke="#51858b" fill="none" stroke-width="3"><path d="M401 111l18-85 21 85M360 44h128L419 25l-59 19M452 110l12-59 16 59M421 64h79"/><path d="M373 44v27m7-27v27" stroke-width="1"/></g>
    <g class="vessel"><path fill="#85b9c5" d="M66 105V65h-5V54h45v11h-5v40z"/><path stroke="#90c7cd" stroke-width="2" d="M82 54V30m-9 10h18m-4 14V43"/>
    <path stroke="#0e3652" stroke-width="5" stroke-dasharray="6 2" d="M65 60h39M71 73h26M71 83h26"/>
    {containers}
    <path fill="#071526" d="M33 97h77l12 5h211l18-9h66l-36 36H56z"/>
    <path fill="#e57846" d="M49 118h343l-11 11H56z"/>
    <path stroke="#a4dae3" stroke-width="2" stroke-dasharray="4 6" d="M354 103h34"/></g>
    <path d="M0 127h500v23H0z" fill="#16414a"/>
    <g class="water"><path stroke="#58b3ba" stroke-width="2" opacity=".65" d="M8 127h100m221 0h139M90 136h98m34-4h69m-12 10h81m46-7h92M44 144h89"/>
    <path stroke="#f1ab6b" stroke-width="2" d="M317 132h70m-80 4h50m-20 7h37"/></g></svg>""")

scope=status.replace('_',' ').capitalize()
markets=d.market.nunique()

def navigate(destination):
    st.session_state['nav']=destination

def open_paper():
    st.link_button('Read research paper ↗', 'https://doi.org/10.5281/zenodo.25630571',width='stretch')

# Keep the two portfolio projects visually consistent while documenting only
# technologies and analytical methods actually used in APL Logistics.
PAPER_DOI = 'https://doi.org/10.5281/zenodo.25630571'
PAPER_PDF = 'https://github.com/venkatasumanth987-ui/apl-logistics/blob/main/reports/APL_Logistics_IEEE_Research_Paper.pdf'
REPO_URL = 'https://github.com/venkatasumanth987-ui/apl-logistics'
PROJECT_VIDEO = 'https://youtu.be/9iERgiap0kI'
TECH_STACK = [
    ('Py', 'Python', 'Implements record generation, filtering, financial aggregation and scenario calculations.'),
    ('Pd', 'pandas', 'Loads tabular records, groups sales and profit, and prepares downloadable tables.'),
    ('Np', 'NumPy', 'Handles percentiles, numeric arrays and the modeled discount-sensitivity series.'),
    ('Pl', 'Plotly', 'Interactive market charts, heatmaps, scatter plots and scenario visualizations.'),
    ('St', 'Streamlit', 'Runs the dashboard, navigation, widgets, filtering and file exports.'),
    ('Gh', 'GitHub', 'Hosts source code, the research paper, documentation and the project video.'),
    ('HTML', 'HTML', 'Structures the custom dashboard landing sections, illustrations and metric cards.'),
    ('CSS', 'CSS', 'Provides the ocean-green interface, responsive layouts, animations and full-width reflow.'),
    ('CSV', 'CSV', 'Supports tabular record loading and filtered data or summary exports.'),
    ('QA', 'AppTest', 'Verifies page navigation, filter resets and numerical outputs without a browser.'),
    ('Git', 'Git', 'Tracks reproducible source revisions and deployment changes.'),
    ('CL', 'Streamlit Cloud', 'Publishes the live interactive dashboard from the GitHub repository.'),
]
LOGO_DIR = ROOT / 'assets' / 'logos'

def section(title, subtitle=''):
    st.html(f'<div class="portfolio-section"><h2>{escape(title)}</h2>'+
            (f'<p>{escape(subtitle)}</p>' if subtitle else '')+'</div>')

def technology_stack():
    section('Technology stack', 'Select a technology to see how it supports this project.')
    parts=[]
    for i,(symbol,name,desc) in enumerate(TECH_STACK):
        logo=LOGO_DIR/f'{symbol}.svg'
        if logo.is_file():
            encoded=b64encode(logo.read_bytes()).decode('ascii')
            badge=f'<span class="tech-logo"><img alt="" src="data:image/svg+xml;base64,{encoded}"></span>'
        else:
            badge=f'<span class="tech-symbol">{escape(symbol)}</span>'
        parts.append(f'<details class="tech-card" style="--delay:{min(i,7)*45}ms"><summary>{badge}<span class="tech-name">{escape(name)}</span><span class="tech-caret" aria-hidden="true">+</span></summary><p>{escape(desc)}</p></details>')
    st.html('<div class="tech-grid">'+''.join(parts)+'</div>')

WORKFLOW = [
    ('Data explorer','Dataset','Explore fields, order-item records and source coverage.','database'),
    ('Overview','Market analysis','Compare net sales, reported profit and margin by geography.','space_dashboard'),
    ('Customers','Customer analysis','Identify profitable accounts, customer tiers and loss exposures.','group'),
    ('Products','Product performance','Find high-sales categories and low-margin products.','inventory_2'),
    ('Discounts','Scenario modeling','Evaluate observed discounts and test a proposed rate.','sell'),
]

def workflow(prefix):
    section('How APL Logistics works', 'Follow the analysis from source records to a pricing scenario.')
    with st.container(key=f'{prefix}_workflow'):
        for i,(col,(target,title,desc,ic)) in enumerate(zip(st.columns(5),WORKFLOW)):
            with col,st.container(border=True):
                st.html(f'<div class="workflow-card" style="--delay:{i*60}ms"><span class="workflow-icon">{icon([0,1,3,4,2][i])}</span><h3>{escape(title)}</h3><p>{escape(desc)}</p></div>')
                st.button('Explore',icon=f':material/{ic}:',on_click=navigate,args=(target,),key=f'{prefix}_{target}',width='stretch',help=f'Open {target}')

def case_story():
    section('From shipment records to better pricing decisions')
    st.html("""
    <div class="story-grid">
      <article class="story-card" style="--delay:0ms"><span class="story-tag">The problem</span><h3>Sales alone do not reveal profitability</h3><p>A high-revenue market, customer or product can still lose money after discounting and recorded costs. Portfolio totals can conceal loss-making transactions.</p></article>
      <article class="story-card" style="--delay:75ms"><span class="story-tag">The solution</span><h3>Compare margin at multiple levels</h3><p>Use sales-weighted profit margins, account tiers, market and product comparisons, and a discount sensitivity model that holds volume and costs constant.</p></article>
      <article class="story-card" style="--delay:150ms"><span class="story-tag">The outcome</span><h3>Evidence for targeted review</h3><p>In the research case, the 1.16 percentage-point observed full-price advantage narrowed to 0.87 points after standardizing product and market weights.</p><small>Research result, not a causal claim or a demo statistic.</small></article>
    </div>""")

def resources(prefix):
    section('Research resources')
    with st.container(key=f'{prefix}_resources'):
        for col,(title,desc,label,url,ic) in zip(st.columns(4),[
            ('Research paper','Read the original case study, analysis and limitations.','Read paper',PAPER_PDF,'description'),
            ('Zenodo publication','Open the research record and DOI metadata.','View on Zenodo',PAPER_DOI,'open_in_new'),
            ('Project walkthrough','Watch the project explanation and analytical approach.','Watch video',PROJECT_VIDEO,'play_circle'),
            ('Source code','Inspect the implementation, demo data generator and tests.','View on GitHub',REPO_URL,'code'),
        ]):
            with col,st.container(border=True):
                st.html(f'<div class="resource-card"><h3>{title}</h3><p>{desc}</p></div>')
                st.link_button(label,url,icon=f':material/{ic}:',width='stretch')

with st.sidebar:
    st.download_button('Export CSV',lambda:d.to_csv(index=False).encode('utf-8-sig'),'synthetic_demo.csv' if is_demo else 'APL_filtered.csv','text/csv',
                       icon=':material/download:',type='primary',disabled=d.empty,width='stretch')
    open_paper()
    st.caption('Exports include customer IDs. Share only with authorized recipients.')

pages={'Home':'home','Overview':'space_dashboard','Data explorer':'database','Customers':'group','Products':'inventory_2','Discounts':'sell','Project':'description'}
page=st.radio('Dashboard section',list(pages),format_func=lambda x:f':material/{pages[x]}: {x}',
              horizontal=True,label_visibility='collapsed',key='nav')

if page=='Home':
    st.html(f"""<div class="landing-hero">
    <div class="landing-copy"><div class="eyebrow">APL LOGISTICS · SUPPLY CHAIN ANALYTICS</div>
    <h1>From shipment<br>to <span>profitability.</span></h1>
    <p>Discover the markets, products and customer groups behind every margin. Explore the numbers, test a discount scenario and review the research.</p>
    <div class="data-badge"><i></i>{mode} · {len(source):,} available records</div></div>
    <div class="landing-illustration">{harbor()}</div>
    </div>""")
    with st.container(key='landing_actions'):
        a,b,c,v=st.columns(4)
        a.button('Explore dashboard',icon=':material/arrow_forward:',type='primary',on_click=navigate,args=('Overview',),width='stretch',key='home_dashboard')
        b.button('How it works',icon=':material/account_tree:',on_click=navigate,args=('Project',),width='stretch',key='home_how')
        c.link_button('Open research paper', PAPER_DOI,icon=':material/description:',width='stretch')
        v.link_button('Watch project video', PROJECT_VIDEO,icon=':material/play_circle:',width='stretch')
    st.html('<div class="section-label">Dataset footprint <span>Before analysis filters</span></div>')
    st.html('<div class="statstrip">' + ''.join(f'<div class="stat" style="--delay:{i*60}ms"><strong>{number:,}</strong><span>{label}</span></div>' for i,(label,number) in enumerate([
        ('Records',len(source)),('Customers',source.customer.nunique()),('Markets',source.market.nunique()),
        ('Countries',source.country.nunique()),('Categories',source.category.nunique()),('Products',source["product"].nunique())]))+'</div>')
    workflow('home')
    case_story()
    technology_stack()
    resources('home')
    st.html('<div class="footer">Boddapati Venkata Sumanth · Unified Mentor internship project</div>')
    st.stop()

if page=='Project':
    st.html('<div class="section-heading page-heading"><div class="eyebrow">PROJECT & RESEARCH</div><h2>How APL Logistics works</h2><p>Customer profitability and discount margin analysis · Unified Mentor</p></div>')
    case_story()
    st.html('<div class="section-heading"><h2>Analysis pipeline</h2><p>From case records to reproducible profitability measures.</p></div>')
    st.html("""<div class="pipeline">
    <div class="flow-step"><b>01 · Dataset</b><p>Read order-item records or generate a reproducible synthetic portfolio.</p></div>
    <div class="flow-step"><b>02 · Filter</b><p>Choose a status, market, segment, product and discount range.</p></div>
    <div class="flow-step"><b>03 · Measure</b><p>Aggregate gross sales, net sales and reported profit.</p></div>
    <div class="flow-step"><b>04 · Explore</b><p>Compare market performance and simulate changes to the discount rate.</p></div>
    </div>""")
    with st.container(border=True):
        panel('Published research report','Results from the original case study. These are separate from the synthetic dashboard.')
        st.markdown('**Customer Profitability and Discount Margin Analysis: An APL Logistics Case Study**  \nBoddapati Venkata Sumanth · Zenodo repository publication · 25 December 2026')
        st.html("""<div class="statstrip research-strip">
        <div class="stat"><strong>59,491</strong><span>Completed case records</span></div>
        <div class="stat"><strong>12.17%</strong><span>Case portfolio margin</span></div>
        <div class="stat"><strong>0.87 pp</strong><span>Standardized discount gap</span></div></div>""")
        st.markdown('The observed full-price margin advantage of 1.16 percentage points narrowed after applying common product and market weights. The comparison does not establish that changing discounts will improve profit.')
        a,b=st.columns(2)
        a.link_button('Open Zenodo DOI', PAPER_DOI,icon=':material/open_in_new:',type='primary',width='stretch')
        b.link_button('Read PDF on GitHub', PAPER_PDF,icon=':material/description:',width='stretch')
    with st.container(border=True):
        panel('Financial definitions')
        st.markdown("""**Net margin** = 100 × total reported profit / total net sales.  
**Discount scenario** = gross sales × (1 − proposed discount rate). Simulated profit changes by the difference in simulated and recorded net sales.  
Account tiers are recalculated from the active selection. Counts are records, because a unique order key is unavailable.""")
        st.caption('Competition, demand, returns and fulfillment costs can change. The simulator keeps volume and costs fixed. Monetary figures retain source units.')
    technology_stack()
    resources('project')
    with st.container(border=True):
        panel('Reproduce the analysis','The fixed-seed synthetic data lets reviewers reproduce the demo without accessing private customer records.')
        st.code('python -m pip install -r requirements.txt\npython -m streamlit run app.py\npython verify.py',language='bash')
        st.button('Explore dashboard',on_click=navigate,args=('Overview',),key='project_overview',width='stretch',type='primary')
    st.html('<div class="footer">Boddapati Venkata Sumanth · Unified Mentor internship project</div>')
    st.stop()

titles={'Overview':'Profitability dashboard','Data explorer':'Data explorer','Customers':'Customer intelligence','Products':'Product performance','Discounts':'Discount simulator'}
st.html(f"""<div class="mast"><div class="ship">{harbor()}</div>
<div class="copy"><div class="source">APL Logistics · {mode}</div>
<h1>{titles[page]}</h1>
<div class="context">{len(d):,} records · {escape(scope)} &nbsp; / &nbsp; {markets} market{'s' if markets!=1 else ''} &nbsp; / &nbsp; {d['product'].nunique()} products</div></div></div>""")
st.html('<div class="scope"><span class="scope-label">Selection</span>' +
        (''.join(f'<span class="filter-chip">{escape(v)}</span>' for v in active_filters) if active_filters else '<span class="filter-chip">Default completed selection</span>') +
        f'<span class="scope-count">{len(d):,} / {len(source):,} records</span></div>')
st.html('<div class="filter-guide">Use the Filters control in the top-left to adjust the portfolio.</div>')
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
        panel('Market performance',f"{lead} · {'net sales' if metric=='Net' else metric.lower()} leader · {ranking.iloc[0][metric]:,.2f}{'%' if metric=='Margin' else ''}" if len(ranking)>1 else str(lead))
        metric=st.radio('Measure',['Profit','Net','Margin'],format_func=lambda m:{'Net':'Net sales','Margin':'Margin %'}.get(m,m),horizontal=True,key='measure',label_visibility='collapsed') or 'Profit'
        bars(ranking,metric,250)
    with r,st.container(border=True):
        panel('Customer segments','Share of net sales')
        seg=seg.sort_values('Net',ascending=False)
        colors=[{'Consumer':TEAL,'Corporate':BLUE,'Home Office':GOLD}.get(k,VIOLET) for k in seg.index]
        fig=go.Figure(go.Pie(labels=seg.index,values=seg.Net,hole=.73,sort=False,direction='clockwise',
            marker=dict(colors=colors,line=dict(color='#10252b',width=3)),textinfo='none',
            hovertemplate='%{label}<br>%{value:,.2f} · %{percent}<extra></extra>'))
        fig.add_annotation(x=.5,y=.5,text=f'<b>{compact(net)}</b><br><span style="font-size:12px">Net sales</span>',font_size=18,font_color=INK,showarrow=False)
        chart(fig,193,dict(t=2,b=3,l=0,r=0))
        st.html(''.join(f'<div class="key"><span><i style="background:{color}"></i>{escape(label)}</span><b>{100*v/net:.1f}%</b></div>' for color,(label,v) in zip(colors,seg.Net.items())))
    market_rows=rollup(d,'market')
    best_profit=market_rows['Profit'].idxmax()
    best_margin=market_rows['Margin'].idxmax()
    total_losses=int((cust.Profit<0).sum())
    signals=[('Profit leader',best_profit,f'{market_rows.loc[best_profit,"Profit"]:,.2f} profit',TEAL),
             ('Margin leader',best_margin,f'{market_rows.loc[best_margin,"Margin"]:.2f}% margin',GOLD),
             ('Accounts with losses',f'{total_losses:,}',f'{total_losses/max(len(cust),1):.1%} of selected customers',RED)]
    st.html('<div class="section-label">Portfolio insights</div><div class="insights">'+''.join(
        f'<article class="insight" style="--accent:{color};--delay:{i*80}ms"><span>{escape(label)}</span><strong>{escape(str(value))}</strong><small>{escape(detail)}</small></article>'
        for i,(label,value,detail,color) in enumerate(signals))+'</div>')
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

elif page=='Data explorer':
    a,b=st.columns(2)
    with a,st.container(border=True):
        panel('Order status distribution','Counts within the selected records')
        statuses_selected=d.status.value_counts().sort_values()
        fig=go.Figure(go.Bar(x=statuses_selected.values,y=statuses_selected.index,orientation='h',
            marker_color=TEAL,marker_cornerradius=6,text=statuses_selected.values,textposition='auto',
            hovertemplate='%{y}: %{x:,} records<extra></extra>'))
        fig.update_yaxes(showgrid=False)
        chart(fig,235)
    with b,st.container(border=True):
        panel('Discount distribution','Recorded discounts and their frequency')
        rates=d.rate.value_counts().sort_index()
        fig=go.Figure(go.Bar(x=100*rates.index,y=rates.values,marker_color=GOLD,marker_cornerradius=5,
            hovertemplate='%{x}% discount · %{y:,} records<extra></extra>'))
        fig.update_xaxes(ticksuffix='%'); fig.update_yaxes(title='Records')
        chart(fig,235)
    with st.container(border=True):
        panel('Record explorer','Search by customer ID, market, country, product or category. Preview is limited to 100 rows.')
        query=st.text_input('Search records',key='record_search',placeholder='e.g. Europe, Lake rod, 900001').strip()
        columns=['customer','market','country','segment','category','product','status','units','gross','net','profit','rate','days']
        fields=[c for c in columns if c in d.columns]
        selected=d
        if query:
            matches=pd.Series(False,index=d.index)
            for col in ['customer','market','country','category','product']:
                matches |= d[col].astype(str).str.contains(query,case=False,regex=False)
            selected=d.loc[matches]
        st.caption(f'{len(selected):,} matching records · {min(100,len(selected)):,} shown')
        st.dataframe(selected[fields].head(100),hide_index=True,width='stretch',height=420,
            column_config={'rate':st.column_config.NumberColumn('Discount fraction',format='%.2f'),
                           'days':st.column_config.NumberColumn('Shipping days')})
        st.download_button('Download matching records',selected[fields].to_csv(index=False).encode('utf-8-sig'),
                           'APL_matching_records.csv','text/csv',disabled=selected.empty,key='records_export',width='stretch')
        st.caption('Customer IDs are included. Use only for authorized analysis.')

elif page=='Customers':
    high=cust[cust.Tier=='High value']
    losses=cust[cust.Tier=='Loss']
    st.info(f'{len(high):,} high-value customers generated {high.Profit.sum():,.2f} in profit. '
            f'Loss-making accounts together contributed {losses.Profit.sum():,.2f}.')
    tier_counts=cust.Tier.value_counts().reindex(['High value','Core','Loss'],fill_value=0)
    st.html('<div class="tierbar" role="img" aria-label="Customer tiers">'+''.join(
        f'<span style="width:{count/len(cust)*100:.2f}%;background:{color}" title="{tier}: {count:,}"></span>'
        for (tier,count),color in zip(tier_counts.items(),[TEAL,BLUE,RED]))+'</div><div class="tier-labels">'+''.join(
        f'<span><i style="background:{color}"></i>{tier}: <b>{count:,}</b></span>'
        for (tier,count),color in zip(tier_counts.items(),[TEAL,BLUE,RED]))+'</div>')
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
            colorscale=[[0,'#9e4353'],[.5,'#182e34'],[1,'#14776b']],zmin=-bound,zmax=bound,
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
        panel('Profit sensitivity curve','Illustrative scenarios from 0% to 50%. Hover to compare modeled profit at each rate.')
        steps=np.arange(0,51)
        projected=profit+gross*(1-steps/100)-net
        f=go.Figure()
        f.add_scatter(x=steps,y=projected,mode='lines',name='Scenario profit',line=dict(color=TEAL,width=3),
                      hovertemplate='%{x}% discount · profit %{y:,.2f}<extra></extra>')
        f.add_scatter(x=[pct],y=[new_profit],mode='markers',name='Selected rate',
                      marker=dict(size=13,color=GOLD,line=dict(color=INK,width=1.5)),
                      hovertemplate='Selected: %{x}% · %{y:,.2f}<extra></extra>')
        f.add_hline(y=profit,line_dash='dot',line_color=BLUE,annotation_text='Recorded profit',
                    annotation_position='top right',annotation_font_color=BLUE)
        f.add_hline(y=0,line_dash='dash',line_color=RED)
        f.update_xaxes(title='Proposed discount',ticksuffix='%')
        f.update_yaxes(title='Simulated profit')
        chart(f,305,dict(t=20,b=12,l=12,r=15))
        st.caption('Dotted blue: recorded profit. Dashed red: zero profit. This is not a demand forecast.')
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
