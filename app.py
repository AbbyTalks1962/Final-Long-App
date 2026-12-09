from pathlib import Path
import html
import numpy as np
import pandas as pd
import streamlit as st
import altair as alt
from engine import snapshot, rank_screen, backtest, curve, peer_reference
from metrics import M, LESSONS, HISTORY_YEARS

st.set_page_config(page_title='Equity Academy | Research Lab',page_icon='📈',layout='wide',initial_sidebar_state='expanded')
st.markdown("""<style>
.block-container{max-width:1320px;padding:2rem 3rem 4rem}
[data-testid="stSidebar"]{background:#eaf0f5;border-right:1px solid #dbe4ed}
[data-testid="stSidebar"] *{color:#17344a}
h1,h2,h3{letter-spacing:-.035em}
.hero{background:linear-gradient(120deg,#10283f,#1a4660);color:white;padding:32px 36px;border-radius:20px;margin-bottom:20px}
.hero h1{font-size:2.5rem;color:white;margin:0 0 8px}.hero p{color:#cfe4ee;max-width:760px;margin:0;font-size:1.06rem}
.eyebrow{font-size:.75rem;letter-spacing:.16em;color:#8ddbd1;font-weight:800}
[data-testid="stMetric"]{background:#f0f5f8;border:1px solid #d7e2ea;border-radius:14px;padding:16px;color:#18374a}
[data-testid="stMetric"] *{color:#18374a}
[data-testid="stVerticalBlockBorderWrapper"]{border-radius:14px}
.stage{padding:15px 18px;border-radius:12px;background:color-mix(in srgb,currentColor 5%,transparent);color:inherit;border:1px solid color-mix(in srgb,currentColor 15%,transparent);margin:8px 0}
.cash-demo{background:color-mix(in srgb,currentColor 5%,transparent);color:inherit;border:1px solid color-mix(in srgb,currentColor 18%,transparent);border-radius:14px;padding:20px;margin:12px 0 20px}
.cash-demo h4{margin:0 0 14px;font-size:1.1rem;color:inherit}
.cash-demo .business{padding:15px 0;border-top:1px solid color-mix(in srgb,currentColor 18%,transparent)}
.cash-demo .bar-label{display:flex;justify-content:space-between;gap:12px;margin:10px 0 5px;flex-wrap:wrap;font-size:15px}
.cash-demo .bar-track{height:24px;background:color-mix(in srgb,currentColor 14%,transparent);border-radius:6px;overflow:hidden}
.cash-demo .bar-fill{height:100%;border-radius:6px}
.stage b{color:inherit}.stage .rail{height:16px;background:color-mix(in srgb,currentColor 14%,transparent);border-radius:7px;overflow:hidden;margin:10px 0}.stage .fill{height:16px;border-radius:7px}
.stTabs [data-baseweb="tab-list"]{gap:12px}.stTabs [data-baseweb="tab"]{font-size:1rem;padding:9px 14px}
@media(max-width:650px){.block-container{padding:1rem}.hero{padding:24px}.hero h1{font-size:1.8rem}}
</style>""",unsafe_allow_html=True)
@st.cache_data(show_spinner=False)
def load():
    d=pd.read_csv(Path(__file__).parent/'historical.csv.gz')
    if d.duplicated(['Ticker','Year']).any(): raise ValueError('Duplicate historical records.')
    return d
try:
    data=load()
except Exception as exc:
    st.error('The included historical.csv.gz file is missing or damaged. Upload historical.csv.gz next to app.py from the project ZIP. Do not unzip the .gz file.')
    st.caption(str(exc));st.stop()
YEARS=sorted(data.Year.unique())
@st.cache_data(show_spinner=False)
def get(year,start_year=None): return snapshot(data,year,start_year=start_year)

def hero(title,desc,kicker):
    st.markdown(f'<div class="hero"><div class="eyebrow">{kicker}</div><h1>{title}</h1><p>{desc}</p></div>',unsafe_allow_html=True)
def fmt(m,x):
    if pd.isna(x):return '—'
    unit=M[m][4]
    return f'{x:.1%}' if unit=='%' else f'{x:.2f}×' if unit=='multiple' else f'{x:.2f}'
def ratio_axis(m):
    name,unit=M[m][0],M[m][4]
    return f'{name} (%)' if unit=='%' else f'{name} (×)' if unit=='multiple' else f'{name} (score)' if m in ['Z','M-score','F-score','MS','MaxMargin'] else name
def metriccards(items):
    for c,(label,value,h) in zip(st.columns(len(items)),items): c.metric(label,value,help=h)
def render_chart(chart):
    """One readable theme for every chart, avoiding dense labels on narrow screens."""
    # Keep the plot transparent and let Streamlit supply theme-aware text.
    # Explicit major tick values on every quantitative axis prevent crowding
    # even when Streamlit supplies the theme. Titles wrap outside the plot.
    if isinstance(chart.title,str):
        st.markdown('**'+chart.title+'**')
        chart.title=alt.Undefined
    # Also display the axis names in theme-aware text, so they remain readable
    # even when the embedded plot is narrow.
    layer=chart.layer[0] if isinstance(chart,alt.LayerChart) else chart
    encoding=layer.encoding
    xt=encoding.x.to_dict().get('title')
    yt=encoding.y.to_dict().get('title')
    if isinstance(xt,str) and isinstance(yt,str):
        st.caption(f'Horizontal axis: {xt}  ·  Vertical axis: {yt}')
    chart=chart.configure_axis(labels=True,ticks=True,domain=True,labelFontSize=12,
        titleFontSize=13,titleFontWeight='bold',labelPadding=9,titlePadding=14,
        titleLimit=0,labelOverlap='greedy',gridOpacity=.22,tickSize=4).configure_view(
        stroke=None,fill='transparent').configure_legend(labelFontSize=12,labelLimit=245,
        titleFontSize=12,padding=10,columns=1,orient='bottom').configure_title(
        fontSize=16,anchor='start',offset=15).configure(background='transparent')
    st.altair_chart(chart,width='stretch',theme='streamlit')

def axis_ticks(lo,hi,integer=False):
    """At most five or six explicitly chosen major ticks, with no minor tick text."""
    span=hi-lo
    if not np.isfinite(span) or span<=0:return [0]
    raw=span/4
    scale=10.**np.floor(np.log10(raw))
    step=next((k*scale for k in [1,2,2.5,5,10] if k*scale>=raw),10*scale)
    if integer:step=max(1,int(np.ceil(step)))
    ticks=np.arange(np.ceil(lo/step)*step,hi+step*1e-8,step)
    return [float(x) for x in ticks]

def numeric_ticks(values,zero=False,integer=False):
    vals=pd.to_numeric(pd.Series(values),errors='coerce').replace([np.inf,-np.inf],np.nan).dropna()
    if vals.empty:return [0]
    low,high=float(vals.min()),float(vals.max())
    if zero:low=min(0,low);high=max(0,high)
    if low==high:
        pad=max(abs(low)*.2,1 if integer else .001)
        low-=pad;high+=pad
    # A little headroom around the observations; explicit values prevent dense ticks.
    pad=(high-low)*.05
    return axis_ticks(low-pad,high+pad,integer)

def cash_example():
    st.markdown('**Same profit, different cash flow**')
    st.caption('Horizontal scale: illustrative amount in dollars ($). Rows: financial measure for each business. Every bar uses the same $20 maximum.')
    blocks=[]
    for name,profit,cash in [('Business A',15,5),('Business B',15,20)]:
        rows=[]
        for label,value,color in [('Reported profit',profit,'#237d89'),('Operating cash flow',cash,'#c16a42')]:
            rows.append(f'<div class="bar-label"><span>{label}</span><strong>${value}</strong></div><div class="bar-track" role="img" aria-label="{label}: ${value} out of ${20}"><div class="bar-fill" style="width:{value/20*100:.0f}%;background:{color}"></div></div>')
        blocks.append(f'<div class="business"><strong>{name}</strong>{"".join(rows)}</div>')
    st.markdown('<div class="cash-demo"><h4>Compare the two businesses</h4><div class="bar-label" aria-label="Dollar scale from zero to twenty"><span>$0</span><span>$10</span><span>$20</span></div>'+''.join(blocks)+'</div>',unsafe_allow_html=True)
    st.write('**Business A:** reports $15 in profit but generates only $5 in operating cash. **Business B:** reports the same profit but generates $20 in operating cash.')


def show_bar(df,x,y,title,color='#287f8a',pct=False,unit=None):
    d=df[[y,x]].copy();d[x]=pd.to_numeric(d[x],errors='coerce').replace([np.inf,-np.inf],np.nan)
    missing=d.loc[d[x].isna(),y].astype(str).tolist()
    d=d.dropna(subset=[x])
    st.markdown('**'+title+'**')
    if d.empty: st.info('No values available for this chart.');return
    integer=not pct and d[x].mod(1).eq(0).all()
    pp=pct and 'percentage points' in (unit or '').lower()
    fmt_axis='.1%' if pct else ',d' if integer else ',.2~f'
    d['Displayed value']=d[x].map(lambda v:f'{v*100:.1f} pp' if pp else f'{v:.1%}' if pct else f'{v:,.2f}'.rstrip('0').rstrip('.') if v%1 else f'{v:,.0f}')
    low=min(0,d[x].min());high=max(0,d[x].max())
    pad=max(high-low,1 if integer else .01)*.28
    lo=float(low-pad if low<0 else 0);hi=float(high+pad)
    if integer:hi=max(1,hi)
    ticks=axis_ticks(lo,hi,integer)
    base=alt.Chart(d).encode(
        x=alt.X(f'{x}:Q',title=unit or x,axis=alt.Axis(format=fmt_axis,values=ticks,labelOverlap='greedy',grid=True,labelExpr="format(datum.value * 100, '.1f') + ' pp'" if pp else alt.Undefined),scale=alt.Scale(domain=[lo,hi],nice=False)),
        y=alt.Y(f'{y}:N',sort=d[y].tolist(),title={'Ratio':'Financial ratio','Signal':'Financial ratio','Year':'Fiscal year','Group':'Company group','Measure':'Comparison measure','Sector':'Industry sector','Business':'Illustrative business','Example':'Research strategy'}.get(y,y),axis=alt.Axis(labelLimit=200,labelPadding=10)))
    bars=base.mark_bar(color=color,cornerRadiusEnd=4,size=20).encode(tooltip=[alt.Tooltip(f'{y}:N'),alt.Tooltip('Displayed value:N',title=unit or x)])
    pos=base.transform_filter(alt.datum[x]>=0).mark_text(align='left',dx=7,fontSize=13,fontWeight='bold').encode(text='Displayed value:N')
    neg=base.transform_filter(alt.datum[x]<0).mark_text(align='right',dx=-7,fontSize=13,fontWeight='bold').encode(text='Displayed value:N')
    render_chart((bars+pos+neg).properties(height=max(150,43*len(d)),padding={'left':4,'right':22,'top':8,'bottom':10}))
    with st.expander('Exact chart values'):
        st.dataframe(d[[y,'Displayed value']].rename(columns={'Displayed value':unit or x}),hide_index=True,width='stretch')
    if missing: st.caption('Unavailable (not shown as zero): '+', '.join(missing))

def trend(frame,title,axis,pct=False):
    d=frame.rename_axis('Year').reset_index().melt('Year',var_name='Measure',value_name='Value')
    st.markdown('**'+title+'**')
    if d.Value.notna().sum()==0:st.info('No historical values available.');return
    base=alt.Chart(d).encode(x=alt.X('Year:O',title='Historical year (calendar year)',axis=alt.Axis(labelAngle=0)),y=alt.Y('Value:Q',title=axis,axis=alt.Axis(format='.1%' if pct else '.3~s',values=numeric_ticks(d.Value))),color=alt.Color('Measure:N',legend=alt.Legend(title=None,orient='bottom'),scale=alt.Scale(range=['#237d89','#c16a42','#5777a6','#8165a8'])),tooltip=[alt.Tooltip('Year:O',title='Year'),alt.Tooltip('Measure:N'),alt.Tooltip('Value:Q',format='.1%' if pct else ',.2f')])
    # No overlapping labels when several series meet; exact values are below.
    render_chart(base.mark_line(point=True,strokeWidth=3).properties(height=300))
    with st.expander('Exact yearly values'):
        st.dataframe(frame.style.format('{:.2%}' if pct else '{:,.2f}',na_rep='Unavailable'),width='stretch')

def yearly_bars(frame,title,unit,pct=True):
    d=frame.rename_axis('Year').reset_index().melt('Year',var_name='Group',value_name='Value').dropna(subset=['Value'])
    st.markdown('**'+title+'**')
    if d.empty:st.info('No values available.');return
    base=alt.Chart(d).encode(x=alt.X('Year:O',title='Historical year (calendar year)',axis=alt.Axis(labelAngle=0)),xOffset='Group:N',y=alt.Y('Value:Q',title=unit,axis=alt.Axis(format='.0%' if pct else ',d',values=numeric_ticks(d.Value,zero=True,integer=not pct))),color=alt.Color('Group:N',legend=alt.Legend(title=None,orient='bottom'),scale=alt.Scale(range=['#237d89','#8b9aae','#c16a42'])),tooltip=[alt.Tooltip('Year:O'),alt.Tooltip('Group:N'),alt.Tooltip('Value:Q',format='.1%' if pct else ',d')])
    render_chart(base.mark_bar(cornerRadiusEnd=4).properties(height=310))
    with st.expander('Exact yearly values'):
        st.dataframe(frame.style.format('{:.2%}' if pct else '{:,.0f}',na_rep='Unavailable'),width='stretch')
def coverage_chart(s,metrics):
    d=pd.DataFrame({'Ratio':[M[m][0] for m in metrics],'Companies with data':[int(s[m].notna().sum()) for m in metrics]})
    show_bar(d,'Companies with data','Ratio','How many companies have each required ratio?',color='#567eaa',unit='Companies with a recorded value')
    st.caption('Each bar counts a real value for one signal. A company can appear in more than one bar. Missing data is not zero; the screen applies the chosen coverage and numerical limits.')
def ratio_lesson(m):
    q,example,caveat=LESSONS[m]
    st.markdown('**What question does it answer?** '+q)
    st.markdown('**Example (made-up classroom numbers):** '+example)
    st.markdown('**What to be careful about:** '+caveat)
    st.caption('Research preference: higher values in '+('long' if M[m][3] else 'short')+' screens; lower values in '+('short' if M[m][3] else 'long')+' screens. This is a model assumption, not a rule about future prices.')
def stage_graph(counts,short):
    st.caption('Rows: screening stages · Bar length: number of companies, relative to the starting group.')
    colors=['#657d98','#4f94bc','#299da5','#b95e47' if short else '#25856b']
    start=counts[0][1]
    last=start
    for i,((label,n),color) in enumerate(zip(counts,colors)):
        diff=last-n; labeltext='Starting group' if i==0 else f'{diff:,} removed · {diff/last:.1%} of this stage' if last else 'No firms entered'
        st.markdown(f'<div class="stage"><b>{html.escape(label)}</b> &nbsp; <strong>{n:,} companies</strong><div class="rail"><div class="fill" style="width:{100*n/max(start,1):.3f}%;background:{color}"></div></div>{labeltext}</div>',unsafe_allow_html=True)
        last=n
def glossary(s,short=None):
    for group in dict.fromkeys(v[1] for v in M.values()):
        with st.expander(group,expanded=group=='Valuation'):
            for m,v in M.items():
                n=int(s[m].notna().sum())
                pref=('Long: '+('higher' if v[3] else 'lower')+' · Short: '+('lower' if v[3] else 'higher')) if short is None else ('Preferred: '+('higher' if v[3]!=short else 'lower'))
                st.markdown(f'**{v[0]}** · {pref} · {n:,} available')
                st.write(v[2])
                if n==0:st.caption('Not calculable for this year; not included in ranking options.')
def styled(frame):
    formats={m:(lambda x,m=m:fmt(m,x)) for m in M if m in frame}
    if 'Score' in frame:formats['Score']='{:.1f}'
    return frame.style.format(formats,na_rep='—')
def config(s,short,key,preset=None,default_cut=50):
    avail=[m for m in M if s[m].notna().any()]
    if not avail:return None
    d=preset or (['STA','Z','M-score','F-score'] if short else ['EY','P/E'])
    defaults=[m for m in d if m in avail] or avail[:1]
    st.markdown('### ① Define the first filter')
    c1,c2,c3=st.columns([1.4,1,1])
    # Keep valid rules when the historical range changes and explicitly flag removed inputs.
    old_gate=st.session_state.get(key+'gate')
    if old_gate is not None and old_gate not in avail:
        st.warning(f'{M[old_gate][0]} is unavailable in the selected data. The first filter has been reset.')
        st.session_state[key+'gate']='STA' if 'STA' in avail else avail[0]
    for widget in [key+'ratios',key+'limits']:
        old=st.session_state.get(widget)
        if old is not None:
            missing=[m for m in old if m not in avail]
            if missing:
                st.warning('No longer available for this history window: '+', '.join(M[m][0] for m in missing)+'. Extend the period to re-enable these measures.')
                st.session_state[widget]=[m for m in old if m in avail]
    gate=c1.selectbox('First ratio to screen',avail,index=avail.index('STA') if 'STA' in avail else 0,format_func=lambda m:M[m][0],key=key+'gate')
    gh=c2.radio('Keep which values?',['Higher','Lower'],index=0 if M[gate][3]!=short else 1,key=key+'gate'+gate)=='Higher'
    cut=c3.slider('Remove weakest matches (%)',0,90,default_cut,5,key=key+'cut',help='Applies to companies that pass data checks and numerical limits.')
    st.info(f'{M[gate][2]}\n\nThis rule keeps companies with **{"higher" if gh else "lower"}** values and removes {cut}% of eligible firms, rounded down to whole companies.')
    gate_demean=st.checkbox('Adjust the first filter for industry differences',key=key+'gatedemean',help='Subtract the industry mean before the first elimination. The reference group is eligible companies.')
    if gate_demean: st.caption('First filter uses ratio minus peer mean, rather than raw ratio. Numerical limits remain based on raw values.')
    st.markdown('### ② Choose the ranking signals')
    st.caption('Rank each remaining company against the others. A high fit score means it matches the chosen direction, not that a profit is expected. Move the importance sliders from 1 (small influence) to 10 (large influence). Changing importance can change scores, ranks and the names selected, but not the number selected. Remove a signal entirely if you do not want it to affect ranking.')
    selected=st.multiselect('Which financial measures should determine the ranking?',avail,default=defaults,format_func=lambda m:M[m][0],key=key+'ratios')
    rules={};thresholds={}
    for m in selected:
        with st.container(border=True):
            a,b,c=st.columns([2.4,1,1])
            a.markdown('**'+M[m][0]+'**');a.caption(M[m][2])
            if m in HISTORY_YEARS: a.caption(f'History required: {HISTORY_YEARS[m]} fiscal years (including the selected year).'+(' Partial checks may be available earlier.' if m=='Quality checks' else ''))
            direction=b.radio('Prefer',['Higher','Lower'],index=0 if M[m][3]!=short else 1,key=key+m+'dir',horizontal=True)
            w=c.slider('Importance (1–10)',1,10,5,key=key+m+'importance',help='Relative influence on the weighted ranking. 10 is twice the influence of 5.')
            rules[m]=(direction=='Higher',w)
    demean=st.checkbox('Compare ranking ratios relative to their industry (demeaning)',key=key+'demean',help='Subtract the mean within each industry among the surviving companies, before ranking each signal.')
    with st.expander('Why compare companies to their industry?'):
        st.markdown('Companies in different industries often have different normal levels of debt, profit margins and valuation. Demeaning removes the group average so we can compare how far each company is above or below its peers.')
        st.markdown('**Classroom example:** a company with an 8% cash-flow yield in an industry averaging 10% is 2 percentage points below its peers. A 6% yield in an industry averaging 3% is 3 points above its peers. The first has the higher raw yield; the second has the higher adjusted yield.')
        st.write('Demeaning subtracts the mean; it does not divide by it or standardize volatility. Groups with fewer than 3 recorded values use the overall mean of the relevant screening stage. A missing ratio stays missing. It changes relative rankings, not financial statements, and is not always better than raw comparison.')
    with st.expander('Optional: strict numerical limits and missing data'):
        st.caption('For example, a minimum Z-score excludes companies with missing Z-scores. Limits apply to raw values before ranking.')
        limits=st.multiselect('Ratios requiring a minimum or maximum',avail,format_func=lambda m:M[m][0],key=key+'limits')
        for m in limits:
            a,b=st.columns(2)
            op=a.radio(M[m][0],['Minimum','Maximum'],index=0 if M[m][3]!=short else 1,key=key+m+'op',horizontal=True)
            v=b.number_input('Limit (write 0.10 for 10%)',value=float(s[m].median()),format='%.4f',key=key+m+'limit')
            thresholds[m]=(op=='Minimum',v)
        coverage=st.slider('Required data coverage across ranking signals (%)',25,100,100,5,key=key+'cover',help='100% requires all selected signals. A missing optional signal at lower coverage gets zero ranking credit, not a fictional measured ratio.')
    st.markdown('### ③ Decide how many companies to select')
    pct=st.slider('Keep strongest matches after the first filter (%)',1,100,15,1,key=key+'pct')
    st.caption('This is a percentage of the surviving companies, not the original 1,000. Importance affects who is selected; this slider controls how many.')
    if not rules: st.warning('Choose at least one ratio to continue.');return None
    return dict(rules=rules,cut=cut,pct=pct,gate=gate,gate_high=gh,thresholds=thresholds,coverage=coverage,demean=demean,gate_demean=gate_demean)
def portfolio(f,cfg):
    rules=cfg['rules']
    out=f[['Rank','Company','Sector','Score']+list(rules)].copy()
    def explain(r):
        total=sum(w for _,w in rules.values())
        signals=sorted([(r[m+' fit']*rules[m][1]/total,m) for m in rules if pd.notna(r[m+' fit'])],reverse=True)
        return '; '.join(f'{m}: {fmt(m,r[m])} (+{v:.1f} score points)' for v,m in signals[:3])
    out['Why selected']=f.apply(explain,axis=1) if len(f) else ''
    return out.reset_index()
def explain_importance(a,cfg,key):
    st.subheader('How the ranking is calculated')
    st.caption('The chart updates when you change the relative importance of the selected ratios.')
    rules=cfg['rules']; total=sum(w for _,w in rules.values())
    weights=pd.DataFrame({'Ratio':[M[m][0] for m in rules],'Share of score':[w/total for _,w in rules.values()]})
    show_bar(weights,'Share of score','Ratio','How much does each ratio influence your score?',pct=True,unit='Share of combined score (%)')
    st.write('**How to read this:** a longer bar means that ratio has more influence on the combined score. All weights add to 100%.')
    if len(a):
        with st.expander('See exactly how a company’s score is calculated',expanded=False):
            t=st.selectbox('Company to explain',a.index.tolist(),format_func=lambda t:f'{t} — {a.loc[t,"Company"]}',key=key+'score_explain')
            contributions=pd.DataFrame([{'Ratio':M[m][0],'Raw ratio':fmt(m,a.loc[t,m]),'Fit score (0–100)':a.loc[t,m+' fit'],'Importance':w,'Score points':(a.loc[t,m+' fit'] if pd.notna(a.loc[t,m+' fit']) else 0)*w/total} for m,(_,w) in rules.items()])
            st.dataframe(contributions.style.format({'Fit score (0–100)':'{:.1f}','Score points':'{:.2f}'},na_rep='Missing'),hide_index=True,width='stretch')
            show_bar(contributions,'Score points','Ratio',f'{t}: where the total score comes from',unit='Points toward combined score (out of 100)')
            st.write(f'**Combined score: {a.loc[t,"Score"]:.2f}/100 · Rank: {int(a.loc[t,"Rank"])} of {len(a)}.** Add the score points to reproduce the result (minor rounding differences are normal).')
            st.caption('Score points = percentile fit × importance ÷ total importance. Missing inputs receive zero credit if allowed by your coverage rule. The score measures fit, not a chance of success.')

def industry_lab(e,a,f,cfg,key):
    st.subheader('Industry comparison lab')
    st.write('Demeaning asks: how far above or below its industry average is this company? It helps separate industry-wide characteristics from differences among individual businesses.')
    stage=st.radio('Which part of the screen to inspect?',['Ranking signals','First filter'],horizontal=True,key=key+'peer_stage')
    first=stage=='First filter'; cohort=e if first else a
    metrics=[cfg['gate']] if first else list(cfg['rules'])
    m=st.selectbox('Ratio to compare against peers',metrics,format_func=lambda m:M[m][0],key=key+'peer_metric')
    available=cohort[cohort[m].notna()]
    if available.empty:st.info('No recorded values survived in this comparison group.');return
    t=st.selectbox('Company to compare',available.index.tolist(),format_func=lambda t:f'{t} — {cohort.loc[t,"Company"]}',key=key+'peer_company')
    means,n,used=peer_reference(cohort,m)
    raw=cohort.loc[t,m]; mean=means.loc[t]; adjusted=raw-mean
    enabled=cfg['gate_demean'] if first else cfg['demean']
    peer_label='Industry mean' if used.loc[t] else 'Screening group mean (fallback)'
    st.caption(f'{t} · {cohort.loc[t,"Industry"]} · {int(n.loc[t])} recorded industry values in the {"eligible group" if first else "first-filter survivors"}.')
    metriccards([('Raw ratio',fmt(m,raw),'As recorded or calculated'),(peer_label,fmt(m,mean),'Average for the comparison group'),('After subtracting mean',fmt(m,adjusted),'Positive means above the reference mean')])
    g=pd.DataFrame({'Measure':['Company raw ratio',peer_label,'Difference (raw − mean)'],'Value':[raw,mean,adjusted]})
    show_bar(g,'Value','Measure','From raw ratio to industry-adjusted ratio',pct=M[m][4]=='%',unit=ratio_axis(m))
    unit=' percentage points' if M[m][4]=='%' else ' ratio units'
    distance=f'{abs(adjusted)*100:.2f}' if M[m][4]=='%' else f'{abs(adjusted):.2f}'
    st.write(f'**Interpretation:** {t} is {distance}{unit} {"above" if adjusted>0 else "below" if adjusted<0 else "from"} the reference average. {"This difference is being used in your screen." if enabled else "Your screen is using raw values; turn on the industry comparison checkbox in the Screener to use this difference."}')
    st.caption('The difference is subtraction, not percent growth. A negative value is not necessarily bad; it depends on the ratio and your chosen direction. Numerical limits always use raw financial ratios.')
    if not used.loc[t]: st.info('Fewer than three recorded values in this industry: the mean of the entire screening group is used instead.')
    other=pd.DataFrame({'Ticker':cohort.index,'Raw value':cohort[m].to_numpy(),'Adjusted value':(cohort[m]-means).to_numpy(),'Industry':cohort.Industry.to_numpy()})
    others=other[other.Industry==cohort.loc[t,'Industry']].dropna().sort_values('Raw value',ascending=False)
    if len(others)>1:
        near=others.head(9)
        if t not in near.Ticker.values:near=pd.concat([near,others[others.Ticker==t]])
        chart=near.melt(id_vars=['Ticker','Industry'],value_vars=['Raw value','Adjusted value'],var_name='Comparison',value_name='Ratio')
        base=alt.Chart(chart).encode(x=alt.X('Ratio:Q',title=ratio_axis(m),axis=alt.Axis(format='.1%' if M[m][4]=='%' else '.3~s',values=numeric_ticks(chart.Ratio))),y=alt.Y('Ticker:N',title='Historical company',sort=near.Ticker.tolist()),color=alt.Color('Comparison:N',scale=alt.Scale(domain=['Raw value','Adjusted value'],range=['#869aaf','#287f8a']),legend=alt.Legend(title=None,orient='bottom')),tooltip=['Ticker:N','Comparison:N',alt.Tooltip('Ratio:Q',format='.1%' if M[m][4]=='%' else '.2f')])
        render_chart(base.mark_point(filled=True,size=100).properties(title='Raw and adjusted ratios for industry peers',height=max(170,len(near)*40)))
        st.caption('Each pair of dots represents one company. The gray dot is the original ratio; the teal dot is its difference from the peer mean. The sample shows up to 10 companies, including your selection.')

def history_coverage(cfg,sectors,test_years,history_length=None):
    """Show what can actually be measured in each saved year under chosen rules."""
    relevant=list(dict.fromkeys(([cfg['gate']] if cfg['cut'] else [])+list(cfg['rules'])+list(cfg['thresholds'])))
    rows=[]; annual=[]
    for year in YEARS:
        snap=get(year,year-history_length+1 if history_length else None)
        if sectors:snap=snap[snap.Sector.isin(sectors)]
        eligible,stage,final=rank_screen(snap,**cfg)
        row={'Fiscal year':str(year),'Companies in scope':len(snap),'Pass data and limits':len(eligible),'Selected':len(final),
             'Later return period':str(year+2) if year in test_years else 'Not available with lag'}
        annual.append(row)
        for m in relevant:
            rows.append({'Year':str(year),'Ratio':M[m][0],'Companies':int(snap[m].notna().sum()),'Share':float(snap[m].notna().mean()) if len(snap) else 0.,'History required':HISTORY_YEARS.get(m,1)})
    st.markdown('**Which years have enough data?**')
    st.dataframe(pd.DataFrame(annual),hide_index=True,width='stretch')
    st.caption('A zero selection means no companies pass the chosen rules for that year. A year with a portfolio but no later return is usable for historical stock analysis, not the conservative backtest.')
    coverage=pd.DataFrame(rows)
    m=st.selectbox('Explore annual data availability for a selected ratio',relevant,format_func=lambda m:M[m][0],key='history_coverage_ratio')
    d=coverage[coverage.Ratio==M[m][0]]
    show_bar(d,'Companies','Year',f'{M[m][0]} — available companies by fiscal year',unit='Number of companies with a recorded ratio')
    n=HISTORY_YEARS.get(m,1)
    st.caption(f'This measure normally uses {n} fiscal year(s), including the signal year. '+('Partial quality checks may be available earlier.' if m=='Quality checks' else 'Earlier years are included automatically whenever needed.')+' Missing inputs are never invented.')
    with st.expander('Coverage of every selected ratio by year'):
        table=coverage.pivot(index='Ratio',columns='Year',values='Companies')
        st.dataframe(table,width='stretch')
        st.caption('Counts are measured before numerical limits and eligibility checks. Compare with the eligibility table above to see the combined effect.')

def open_company(t,y):
    st.session_state['page']='Stock analysis';st.session_state['stock']=t;st.session_state['stockyear']=y
def send_test(side,cfg,sectors,history_length):
    st.session_state['page']='Investing basics';st.session_state['imported']=(side,cfg,sectors,history_length);st.session_state['btmode']='Use saved screen'
with st.sidebar:
    st.markdown('## EQUITY ACADEMY')
    st.caption('Understand · Explore · Experiment')
    st.caption('Theme-matched charts edition')
    page=st.radio('Choose a workspace',['Long strategy','Short strategy','Stock analysis','Investing basics'],key='page')
    st.divider()
    st.metric('Companies included',data.Ticker.nunique())
    st.caption('Frozen education dataset • 2014–2018 annual financials; source price changes through 2019. No live prices.')
    st.markdown('**How to use this app**')
    st.caption('Read the overview → adjust your screen → study the historical portfolio → test the idea in Investing basics.')
    with st.expander('Data sources & limitations'):
        st.write('The 1,000-company cohort is selected for consistent historical coverage, not returns. Historical data from Nicolas Carbone’s 200+ Financial Indicators dataset; JANalytics supplies company names/industry labels only. No current financials are used.')
        st.markdown('[Historical dataset](https://www.kaggle.com/datasets/cnic92/200-financial-indicators-of-us-stocks-20142018) · [JANalytics](https://github.com/JANalytics/us-stock-universe)')
        st.caption('Historical ticker/name matches may be imperfect. Only the supplied sample is analyzed; survivor bias, historical date uncertainty and data errors limit interpretation.')
if page in ['Long strategy','Short strategy']:
    short=page.startswith('Short')
    hero('Short strategy' if short else 'Long strategy','Study companies showing financial weakness and accounting warning signals.' if short else 'Explore the relationship between low valuations, cash generation and financial quality.','01 / HISTORICAL STOCK SCREENER')
    st.caption('Classroom research only — historical company selection, not current investment advice or trade instructions.')
    st.subheader('Choose the years of financial statements to use')
    st.caption('Select the first and last fiscal year for your company analysis. This date range controls the actual historical data available to calculate the ratios below.')
    top1,top2=st.columns([1.4,1])
    start,year=top1.select_slider('Historical financial year range',options=YEARS,value=(YEARS[0],YEARS[-1]),key=page+'history_range')
    sectors=top2.multiselect('Sectors to study (all if blank)',sorted(data.Sector.dropna().unique()),key=page+'sector')
    history_length=year-start+1
    s=get(year,start)
    metriccards([('Statements included',f'{start}–{year}' if start!=year else str(year),'Only these years are used'),('Years of history',str(history_length),'Consecutive annual observations available in the selected period'),('Ranking as of',str(year),'Single-year measures use the last year; multi-year measures look backwards from it')])
    st.info(f'Your final historical ranking is based on {year}. Single-year ratios use {year}; multi-year ratios can use up to {history_length} consecutive annual observations from the selected window. To rank using all {history_length} years, choose a {history_length}-year measure below.' if history_length>1 else f'Only {year} is selected. Expand the range to include previous financial statements and unlock multi-year measures.')
    with st.expander('Which ratios can I calculate with this history?',expanded=True):
        st.write('Some ratios require more than one statement: the M-score uses two consecutive years, and the full F-score estimate here requires three. The multi-year averages and growth measures are separate classroom metrics; they are not the book’s seven-year models.')
        counts=[]
        for n in range(1,6):
            usable=[m for m in M if HISTORY_YEARS.get(m,1)==n and s[m].notna().any()]
            counts.append({'Years required':n,'Measures with recorded values':len(usable),'Examples':', '.join(M[m][0] for m in usable[:3]) or 'None in this window'})
        st.dataframe(pd.DataFrame(counts),hide_index=True,width='stretch')
        st.caption('Partial quality checks may be available before three years. Counts reflect whether at least one company has a usable value; individual companies may still lack required information.')
    if sectors:s=s[s.Sector.isin(sectors)]
    overview,screen,analysis,finaltab=st.tabs(['Overview','Screener · adjust here','Stage analysis','Final portfolio'])
    with overview:
        st.subheader('The idea in plain English')
        c1,c2=st.columns(2)
        with c1.container(border=True):
            st.markdown('**What are we looking for?**')
            st.write('Weak finances and possible accounting red flags. A falling share price would benefit a short position before costs, but weak businesses do not always fall.' if short else 'A company that is inexpensive relative to its earnings or cash flow, without obvious warning signs. Cheap does not automatically mean good.')
        with c2.container(border=True):
            st.markdown('**What could go wrong?**')
            st.write('A short position can lose more than its original exposure when prices rise; the simplified classroom test cannot model every real-world risk.' if short else 'A low valuation can indicate real problems, such as declining profits. Combining valuation and quality is a way to study this risk.')
        st.subheader('From 1,000 companies to one portfolio')
        st.write('First check data and optional limits. Next remove the companies least suited to the chosen first ratio. Rank the survivors and keep the strongest matches. Open **Screener · adjust here** to change the rules.')
        st.subheader('Understand each financial ratio')
        glossary(s,short)
    with screen:
        st.subheader('Build your own screening rules')
        cfg=config(s,short,page)
        if cfg is not None:
            e,a,f=rank_screen(s,**cfg)
            st.subheader('Your screening results (historical data)')
            metriccards([('Starting companies',f'{len(s):,}','Companies in scope'),('Meet requirements',f'{len(e):,}','Data and numerical limits'),('Survive first filter',f'{len(a):,}','After elimination'),('Final portfolio',f'{len(f):,}','Historical picks matching rules')])
            stage_graph([('Starting group',len(s)),('Pass data and numerical limits',len(e)),('Survive initial ratio filter',len(a)),('Final portfolio',len(f))],short)
            st.caption('Each reduction is explained using the number entering that stage. Changing controls recalculates all results immediately.')
            explain_importance(a,cfg,page)
            if cfg['rules']: coverage_chart(s,list(dict.fromkeys([cfg['gate']]+list(cfg['rules']))))
            if not len(f):st.warning('No companies survived. Try fewer signals, softer limits or a larger selection percentage.')
        else:e=a=f=None
    with analysis:
        st.subheader('Why companies were kept or removed')
        if cfg is not None:
            m=cfg['gate']
            st.write(f'**Initial filter: {M[m][0]}** — {M[m][2]}')
            st.write(f'{len(s)-len(e)} companies failed the data requirements or limits. {len(e)-len(a)} companies were eliminated by the initial ranking. {len(a)-len(f)} did not make the final cut.')
            g=pd.DataFrame({'Group':['Eligible','After first filter','Final portfolio'],'Median':[e[m].median(),a[m].median(),f[m].median()]})
            show_bar(g,'Median','Group','Typical ratio before and after screening',pct=M[m][4]=='%',unit=ratio_axis(m))
            st.write(f'**Read the bars:** the eligible group had a typical value of {fmt(m,e[m].median())}; after the first filter it was {fmt(m,a[m].median())}. The final portfolio median was {fmt(m,f[m].median())}.')
            st.caption('The median is the middle company’s value. Use it to see whether the screen shifts the characteristics you wanted. These bars always display raw financial ratios, even when industry adjustment is enabled.')
            m=st.selectbox('Explore a ranking signal',list(cfg['rules']),format_func=lambda k:M[k][0],key=page+'inspect')
            st.write(M[m][2])
            st.write(f'**Your direction:** {"higher" if cfg["rules"][m][0] else "lower"} preferred.')
            # Normalize to the size of each group so a small portfolio remains comparable.
            hist=pd.concat([s[[m]].assign(Group='Starting group'),f[[m]].assign(Group='Final portfolio')]).dropna()
            if len(hist):
                # Quartiles are based on the full starting group; no extreme-value clipping.
                ref=s[m].dropna()
                edges=np.unique(ref.quantile([0,.25,.5,.75,1]).to_numpy())
                if len(edges)>1:
                    edges[0]=-np.inf;edges[-1]=np.inf
                    bounds=[f'Band {i+1}' for i in range(len(edges)-1)]
                    hist['Band']=pd.cut(hist[m],edges,labels=bounds,include_lowest=True)
                    grouped=hist.groupby(['Group','Band'],observed=False).size().rename('Count').reset_index()
                    grouped['Share']=grouped.Count/grouped.groupby('Group').Count.transform('sum').replace(0,np.nan)
                    grouped['Range']=grouped.Band.astype(str).map({b:('Up to '+fmt(m,edges[i+1]) if i==0 else 'Above '+fmt(m,edges[i]) if i==len(bounds)-1 else fmt(m,edges[i])+' to '+fmt(m,edges[i+1])) for i,b in enumerate(bounds)})
                    base=alt.Chart(grouped).encode(x=alt.X('Band:N',sort=bounds,title='Ratio bands (low to high)',axis=alt.Axis(labelAngle=0)),xOffset='Group:N',y=alt.Y('Share:Q',title='Share of each group (%)',axis=alt.Axis(format='.0%',values=[0,.25,.5,.75,1]),scale=alt.Scale(domain=[0,1.1])),color=alt.Color('Group:N',legend=alt.Legend(title=None,orient='bottom'),scale=alt.Scale(domain=['Starting group','Final portfolio'],range=['#91a4b7','#237d89'])),tooltip=['Group:N','Range:N','Count:Q',alt.Tooltip('Share:Q',format='.1%')])
                    render_chart(base.mark_bar(cornerRadiusEnd=3).properties(title='Where do selected companies fall?',height=310))
                    with st.expander('Exact band counts and percentages'):
                        st.dataframe(grouped[['Group','Range','Count','Share']].style.format({'Share':'{:.1%}'}),hide_index=True,width='stretch')
                    st.caption('Each bar is a percentage within its own group, not a count. Band 1 is the lowest ratio range; the last band is the highest. Hover for the actual ranges and counts.')
                    st.write('**Band ranges:** '+ ' · '.join(f'{b}: {grouped.loc[grouped.Band==b,"Range"].iloc[0]}' for b in bounds))
                else: st.info('All available starting values are identical, so ratio bands would not be informative.')
            st.caption('Overlap is normal: the combined ranking considers several measures, not only this one.')
            if len(f):
                compare=pd.DataFrame({'Signal':[M[k][0] for k in cfg['rules']],'Average fit score':[f[k+' fit'].fillna(0).mean() for k in cfg['rules']]})
                show_bar(compare,'Average fit score','Signal','How closely does the portfolio match each signal?',unit='Average fit score (0–100)')
                st.caption('100 is the strongest relative fit in the ranking group; zero credit is assigned to missing ranking inputs. The score is not a percentage return or a probability.')
            industry_lab(e,a,f,cfg,page)
            rank=a[['Company',m,m+' adjusted',m+' fit','Score','Rank']].copy()
            st.dataframe(styled(rank),width='stretch')
            audit=s[['Company','Sector']].copy();audit['Outcome']='Data or numerical limit failed';audit.loc[e.index,'Outcome']='Removed by first filter';audit.loc[a.index,'Outcome']='Ranked, not selected';audit.loc[f.index,'Outcome']='Final portfolio'
            st.download_button('Download every company’s screening outcome',audit.to_csv(),file_name='screening-audit.csv',key=page+'audit')
    with finaltab:
        st.subheader('Final historical portfolio')
        st.caption(f'Historical financial statements: {start}–{year} · ranking as of {year}.')
        if cfg is not None and len(f):
            out=portfolio(f,cfg)
            st.success(f'{len(f)} real companies match this historical strategy. Rank 1 has the highest combined fit score.')
            st.dataframe(styled(out),hide_index=True,width='stretch',height=440)
            st.download_button('Download entire portfolio',out.to_csv(index=False),'historical_portfolio.csv',key=page+'export')
            counts=out.Sector.value_counts().rename_axis('Sector').reset_index(name='Companies')
            show_bar(counts,'Companies','Sector','Portfolio companies by sector',unit='Number of companies')
            st.caption('A longer bar means more companies from that sector. These are counts, not allocation weights.')
            if len(counts): st.write(f'The largest sector in this historical result is **{counts.iloc[0].Sector}**: {counts.iloc[0].Companies} of {len(f)} companies ({counts.iloc[0].Companies/len(f):.1%}).')
            st.caption('Concentration can matter because companies in the same sector may respond to similar events.')
            t=st.selectbox('Study a company from this portfolio',f.index.tolist(),format_func=lambda t:f'{t} — {f.loc[t,"Company"]}',key=page+'company')
            st.button('Open stock analysis',on_click=open_company,args=(t,year),key=page+'open')
            st.button('Explore these rules in historical testing',on_click=send_test,args=(short,cfg,sectors,history_length),key=page+'test')
        else:st.info('Adjust the screen to form a historical portfolio.')
elif page=='Stock analysis':
    hero('Company explorer','Learn what financial statements say about a real historical business.','02 / INDIVIDUAL STOCK ANALYSIS')
    st.info('Search only the 1,000 historical companies included in this app. Tickers may have changed since 2018.')
    names=data.drop_duplicates('Ticker').set_index('Ticker').Company
    c1,c2=st.columns([2,1])
    t=c1.selectbox('Search company or ticker',sorted(names.index),format_func=lambda t:f'{t} — {names[t]}',key='stock')
    y=c2.selectbox('Financial year',YEARS,index=len(YEARS)-1,key='stockyear')
    s=get(y);r=s.loc[t];q=data[data.Ticker==t].sort_values('Year').set_index('Year')
    st.header(f'{t}  |  {r.Company}');st.caption(f'{r.Sector} • {r.Industry} • Historical fiscal year {y}')
    metriccards([('Revenue',f'${r.sales/1e9:,.2f}B','Annual revenue'),('Net income',f'${r.net_income/1e9:,.2f}B','Annual profit or loss'),('Operating cash flow',f'${r.cfo/1e9:,.2f}B','Cash generated by operations'),('Enterprise yield',fmt('EY',r.EY),'EBIT / enterprise value')])
    a,b,c,d=st.tabs(['Financial story','Ratio explorer','Financial statements','Company directory'])
    with a:
        st.subheader('Is the business growing? Are profits backed by cash?')
        trend(q[['sales']].rename(columns={'sales':'Revenue'})/1e9,'Annual revenue','USD billions')
        st.caption('Revenue shows how much the company sells, not how much profit it keeps.')
        trend(q[['net_income','cfo']].rename(columns={'net_income':'Net income','cfo':'Operating cash flow'})/1e9,'Reported profits versus operating cash','USD billions')
        st.caption('Compare earnings with cash. A persistent difference is worth investigating.')
        st.subheader('Financial health through time')
        trend(pd.DataFrame({'Gross margin':q.gross_profit/q.sales.where(q.sales>0),'Operating margin':q.ebit/q.sales.where(q.sales>0)}),'How much of each sales dollar remains?','Share of sales (%)',pct=True)
        st.caption('Gross margin removes direct costs. Operating margin also reflects operating expenses. A falling line suggests less profit per dollar of sales.')
        trend(q[['total_debt','cash']].rename(columns={'total_debt':'Total debt','cash':'Cash and investments'})/1e9,'Debt compared with available cash','USD billions')
        st.caption('These are balance-sheet amounts, not a repayment schedule. Debt above cash does not itself imply financial distress.')
        st.subheader('Historical share-price changes')
        returns=q.forward_return.copy();returns.index=returns.index+1
        yearly_bars(returns.rename('Annual price change').to_frame(),'Annual price increases and decreases','Price change (%)')
        st.write('**Reading this graph:** bars above zero are price increases, below zero are declines. Extreme source observations may reflect data errors.')
        st.caption('These are observed annual percentage changes in the dataset, not live prices or price forecasts.')
    with b:
        m=st.selectbox('Choose a ratio to understand',list(M),format_func=lambda m:M[m][0])
        st.subheader(M[m][0]);st.write(M[m][2])
        if m in HISTORY_YEARS:st.caption(f'History used: up to {HISTORY_YEARS[m]} fiscal years, including the selected year. The calculations use the earlier saved years automatically.' if m=='Quality checks' else f'History required: {HISTORY_YEARS[m]} fiscal years, including the selected year. Earlier saved years are used automatically.')
        peers=s[s.Sector==r.Sector]
        g=pd.DataFrame({'Group':[t,'Sector median','Full sample median'],'Value':[r[m],peers[m].median(),s[m].median()]})
        show_bar(g,'Value','Group','Compare with the same historical year',pct=M[m][4]=='%',unit=ratio_axis(m))
        ratio_lesson(m)
        history=pd.DataFrame({M[m][0]:[get(yy).loc[t,m] for yy in YEARS]},index=YEARS)
        trend(history,'How this ratio changed over time',ratio_axis(m),pct=M[m][4]=='%')
        st.caption('A missing observation remains missing. Look for sustained changes, not just a single year.')
        st.write(f'**Company: {fmt(m,r[m])}** · Sector median: {fmt(m,peers[m].median())}')
        st.caption('A high or low ratio is not automatically good or bad. Context matters; use the strategy overview for direction. Peer comparisons use sector medians, not averages.')
        vals=pd.DataFrame([{'Ratio':v[0],'Company value':fmt(k,r[k]),'Sector median':fmt(k,peers[k].median()),'Long preference':'Higher' if v[3] else 'Lower','Short preference':'Lower' if v[3] else 'Higher'} for k,v in M.items()])
        st.dataframe(vals,hide_index=True,width='stretch')
        glossary(s)
    with c:
        st.write('Annual financial statement line items from the archived source. Shown in USD millions as reported by the dataset. These are selected lines, not complete audited filings.')
        groups={'Income statement':{'sales':'Revenue','cost':'Cost of revenue','gross_profit':'Gross profit','sga':'Selling, general and administrative expense','ebit':'Operating earnings (EBIT)','interest':'Interest expense','net_income':'Net income'},'Balance sheet':{'total_assets':'Total assets','current_assets':'Current assets','cash':'Cash and short-term investments','receivables':'Receivables','ppe':'Property, plant & equipment','liabilities':'Total liabilities','current_liab':'Current liabilities','total_debt':'Total debt','lt_debt':'Long-term debt','equity':'Shareholders’ equity','retained':'Retained earnings'},'Cash flow statement':{'cfo':'Operating cash flow','capex':'Capital expenditure','investing':'Investing cash flow','financing':'Financing cash flow','issuance':'Net share issuance / buybacks','dividends':'Dividend payments','fcf':'Free cash flow'}}
        for title,cols in groups.items():
            st.subheader(title)
            st.dataframe((q[list(cols)].rename(columns=cols).T/1e6).style.format('{:,.1f}',na_rep='—'),width='stretch')
        st.download_button('Download financial statement records',q.to_csv(),'financial_statements.csv')
    with d:
        st.dataframe(data.drop_duplicates('Ticker')[['Ticker','Company','Sector','Industry']].sort_values('Ticker'),hide_index=True,width='stretch',height=500)
else:
    hero('Investing basics','Understand the concepts, explore evidence from the past and experiment in a safe classroom environment.','03 / LEARN & BACKTEST')
    st.warning('Past performance does not predict future returns. This app uses five historical financial years, 2014–2018, with annual return observations through 2019. It is not a current trading tool.')
    learn,guide,examples,lab=st.tabs(['Learn the basics','Ratio dictionary','Strategy examples','Historical testing lab'])
    with learn:
        st.subheader('What does going long or short mean?')
        st.write('Here is a simple illustration using a starting stock price of $100. Positive bars show gains; negative bars show losses, before costs.')
        demo=pd.DataFrame({'Price at end':['$80','$100','$120'],'Long position':[-20,0,20],'Short position':[20,0,-20]}).melt('Price at end',var_name='Position',value_name='Gain or loss')
        render_chart(alt.Chart(demo).mark_bar(cornerRadiusEnd=4).encode(x=alt.X('Price at end:N',title='Ending stock price ($)',sort=['$80','$100','$120'],axis=alt.Axis(labelAngle=0)),xOffset='Position:N',y=alt.Y('Gain or loss:Q',title='Gain / loss ($)',axis=alt.Axis(values=[-20,-10,0,10,20],format='$d')),color=alt.Color('Position:N',scale=alt.Scale(range=['#27896d','#bf725b'])),tooltip=list(demo.columns)).properties(height=300))
        st.caption('The horizontal axis shows three possible ending prices. The vertical axis is the illustrative change in dollars. This example excludes costs and does not recommend either position.')
        for heading,body in [('Long investing','A long position benefits from a price increase, and loses when the price falls. A low valuation and financial strength are different concepts.'),('Short selling','A short position benefits from a price decline before costs. A price rise can generate losses beyond the amount initially at risk.'),('Value versus quality','Valuation asks what you pay. Quality asks how well the business operates and whether earnings are supported by cash.'),('What is backtesting?','Use old financial information to define a selection rule. Observe later returns and compare with a benchmark. Never use the later return to select the historical portfolio.'),('Why even a great graph can mislead','Too few years, survivor bias, unreliable reporting dates and trying hundreds of rules until one appears profitable can all exaggerate evidence.')]:
            with st.container(border=True):
                st.markdown('**'+heading+'**');st.write(body)
    with guide:
        st.subheader('Ratios are questions about a business, not predictions')
        st.write('Raw dollar amounts are difficult to compare across small and large companies. A ratio divides one financial number by another to give context. Percentages show amounts per 100; multiples show how many times one amount covers another.')
        st.markdown('### Five questions to ask')
        for group,question in [('Valuation','How expensive was the business relative to earnings, cash or assets?'),('Profitability','How much profit or cash did its operations generate?'),('Financial health','Could it meet obligations and sustain financial activity?'),('Accounting reliability','Were accounting earnings supported by cash and credible balances?'),('Growth & consistency','How did the business change over time?')]:
            st.markdown(f'**{group}:** {question}')
        st.markdown('### Explore any ratio')
        group=st.selectbox('Choose a topic',list(dict.fromkeys(v[1] for v in M.values())),key='lesson_group')
        choices=[m for m,v in M.items() if v[1]==group]
        m=st.selectbox('Choose a ratio',choices,format_func=lambda m:M[m][0],key='lesson_ratio'+group)
        with st.container(border=True):
            st.subheader(M[m][0])
            st.write(M[m][2]);ratio_lesson(m)
            count=int(get(YEARS[-1])[m].notna().sum())
            st.caption(f'Historical data coverage in 2018: {count:,} out of 1,000 companies. '+('Not calculated in this app.' if not count else 'Available where the required inputs exist.'))
        st.subheader('Why some ratios need several years')
        st.write('A single-year ratio is a snapshot. Growth, consistency and accounting-change measures need earlier observations. For example, the Beneish M-score compares two annual statements, while the full estimated F-score here needs three fiscal-year observations. A 3-year average ROA for 2016 uses 2014, 2015 and 2016, never 2017 or 2018.')
        st.dataframe(pd.DataFrame({'Signal year':['2014','2015','2016','2017','2018'],'3-year calculation':['Unavailable','Unavailable','2014–2016','2015–2017','2016–2018'],'Later return with conservative lag':['2016','2017','2018','2019','Unavailable']}),hide_index=True,width='stretch')
        st.caption('New multi-year measures use two to five consecutive annual observations. A 5-year measure is available at most in 2018; it is useful for company analysis but cannot be return-tested with the conservative lag. Exact book-specific seven-year measures still need additional data.')
        st.subheader('Practice: the price-to-earnings ratio')
        st.caption('Made-up classroom numbers. Change either input to see the mathematical relationship; these are not real company prices.')
        c1,c2=st.columns(2)
        price=c1.slider('Illustrative share price ($)',10,100,30,5)
        eps=c2.slider('Illustrative annual earnings per share ($)',1,10,3)
        st.metric('Illustrative P/E',f'{price/eps:.1f}×',help='Share price divided by annual earnings per share.')
        st.write(f'A price of {price} dollars and annual earnings of {eps} dollars per share give {price/eps:.1f}×. Holding earnings fixed, a higher price increases P/E; holding price fixed, higher earnings decrease it.')
        st.subheader('Practice: profit is not the same as cash')
        cash_example()
        st.caption('Both businesses report $15 of profit. With $100 of assets, A has STA of +10% while B has STA of −5%. This is a difference in cash backing, not proof of accounting fraud.')
        st.subheader('Practice: why importance changes the ranking')
        st.caption('Invented scores for two classroom businesses. 100 is the best relative fit, not a predicted return.')
        importance=st.slider('Importance of valuation (remaining share goes to quality)',0,100,50,5,key='teach_importance')
        example=pd.DataFrame({'Business':['Business A','Business B'],'Combined fit score':[90*importance/100+40*(1-importance/100),50*importance/100+85*(1-importance/100)]})
        show_bar(example,'Combined fit score','Business','How priorities can change which business ranks first',unit='Weighted score out of 100')
        st.write('Business A has valuation fit 90 and quality fit 40; B has valuation fit 50 and quality fit 85. When you emphasize one characteristic, the relative ranking can change.')
        st.subheader('Practice: industry demeaning')
        st.caption('Invented cash-flow yields for two businesses in different industries.')
        peer_demo=pd.DataFrame({'Business':['Business A','Business B'],'Raw yield':[.08,.06],'Industry mean':[.10,.03]})
        peer_demo['Yield minus industry mean']=peer_demo['Raw yield']-peer_demo['Industry mean']
        st.dataframe(peer_demo.style.format({'Raw yield':'{:.0%}','Industry mean':'{:.0%}','Yield minus industry mean':lambda x:f'{x*100:+.0f} pp'}),hide_index=True,width='stretch')
        show_bar(peer_demo,'Raw yield','Business','Before: compare raw cash-flow yields',pct=True,unit='Cash-flow yield (%)')
        show_bar(peer_demo,'Yield minus industry mean','Business','After: compare differences from industry averages',pct=True,unit='Difference from mean (percentage points)')
        st.write('A has the higher raw yield, but B is further above its own industry mean. The comparison changes because their industries have different average yields. Demeaning does not change the original financial ratio.')
        st.caption('You can turn this comparison on or off in either strategy and in the historical testing lab. Industry mean comparisons are not proof of financial quality or future returns.')
        st.markdown('### Complete reference guide')
        glossary(get(YEARS[-1]))
        st.caption('Further reading: [CFA Institute — Financial analysis techniques](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/financial-analysis-techniques).')
    with examples:
        st.subheader('Same question, different research strategy')
        for name,desc in [('Value + quality','Combines enterprise yield, book-to-market, gross profitability and low accruals. The idea is to look beyond cheapness.'),('Cheap only','Uses low positive P/E alone. A cheap company might have weak operating results, so this tests a narrower hypothesis.'),('Financial weakness','Uses high accruals, low Z-score and lower cash generation. The test studies whether those characteristics were followed by lower prices.')]:
            with st.container(border=True):
                st.markdown('### '+name);st.write(desc)
        st.info('Open the Historical testing lab to compare the first two examples on the same years. A strategy can look effective in one period and ineffective in another. The measured evidence determines the outcome.')
    with lab:
        st.subheader('Test a historical research idea')
        imported=st.session_state.get('imported')
        mode=st.radio('Starting point',['Build your own','Use saved screen'] if imported else ['Build your own'],horizontal=True,key='btmode')
        history_length=None
        if mode=='Use saved screen':
            short,cfg,sectors=imported[:3]
            history_length=imported[3] if len(imported)>3 else None
            if history_length:st.caption(f'Using a rolling window of up to {history_length} fiscal years ending at each historical signal year, matching the imported screener period length.')
            st.write('Imported '+('short' if short else 'long')+' rules and sector choices. Select Build your own to create a separate experiment.')
        else:
            preset=st.selectbox('Start from a strategy',['Value + quality','Cheap only','Financial weakness','Custom'])
            short=st.radio('Historical position studied',['Long','Short'],index=int(preset=='Financial weakness'),horizontal=True,key='side'+preset)=='Short'
            sectors=st.multiselect('Limit to sectors (optional)',sorted(data.Sector.dropna().unique()),key='btsector')
            defaults={'Value + quality':['EY','BTM','GPA','STA'],'Cheap only':['P/E'],'Financial weakness':['STA','Z','CFOA'],'Custom':['EY','STA']}[preset]
            cfg=config(get(YEARS[-1]),short,'bt'+preset+str(short),defaults,default_cut=0 if preset=='Cheap only' else 50)
        st.subheader('Choose the historical period')
        st.write(f'The saved file contains annual financial statements from {YEARS[0]} to {YEARS[-1]}. Multi-year ratios automatically look backwards from each signal year, even when those earlier years are outside your selected testing window.')
        test_years=[y for y in YEARS if y+1 in YEARS and data.loc[data.Year==y+1,'forward_return'].notna().any()]
        if cfg:
            history_coverage(cfg,sectors,test_years,history_length)
        window=st.select_slider('Historical financial years used to select companies',options=test_years,value=(test_years[0],test_years[-1]),key='test_window_all')
        ys=[y for y in test_years if window[0]<=y<=window[1]]
        st.caption('For each fiscal year, the test uses the following year’s return record (e.g. 2014 financials → source 2016 price variation). This conservative extra year reduces reporting-date lookahead risk. Exact filing and trade dates are unavailable. The final financial year is included in the coverage table but cannot be return-tested under this timing rule.')
        c1,c2=st.columns(2);fee=c1.number_input('Simulated trading cost per side (basis points)',0,1000,10,5);borrow=c2.number_input('Annual short borrowing cost (%)',0.,100.,2.,.5)
        compare=st.checkbox('Compare value + quality and cheap-only examples on the same years',value=True)
        st.warning('The archived price-change data contains a few unusually large observations (potential source/split errors). Use the sensitivity option to see how much such observations affect the results.')
        sensitivity=st.checkbox('Sensitivity check: cap annual gains at +300% (not actual returns)',value=False)
        if st.button('Run historical backtest',type='primary',disabled=cfg is None):
            testdata=data.copy()
            extreme=int((testdata[testdata.Year.isin([y+1 for y in ys])].forward_return>3).sum())
            if sensitivity:testdata['forward_return']=testdata.forward_return.clip(upper=3)
            r,mem=backtest(testdata,ys,short,cfg,sectors,fee,borrow,history_length=history_length)
            comp={}
            if compare:
                for labname,keys in [('Value + quality',['EY','BTM','GPA','STA']),('Cheap only',['P/E'])]:
                    ec=dict(rules={m:(M[m][3],1) for m in keys},cut=0,pct=cfg['pct'],coverage=100)
                    rr,_=backtest(testdata,ys,False,ec,sectors,fee)
                    comp[labname]=rr.Strategy
            st.session_state['backtest_result']=(r,mem,comp,short,sensitivity,extreme)
        if 'backtest_result' in st.session_state:
            r,mem,comp,short,sensitivity,extreme=st.session_state['backtest_result']
            st.caption(f'{extreme} source price changes exceed +300% in the tested years. '+('Sensitivity result: gains capped at +300%; not unmodified historical returns.' if sensitivity else 'Raw source price changes are retained; large observations can dominate arithmetic averages.'))
            st.subheader('Results from the last test')
            st.caption('Change controls and click Run historical backtest to update. Starting balance is indexed to 100, not an actual investment.')
            colname='Short research strategy' if short else 'Long research strategy'
            # Each series begins at its first observed year; only compound consecutive observations.
            series={colname:r.Strategy,'Eligible universe (long)':r.Universe,**comp}
            vals=pd.DataFrame(index=[int(r['Return year'].iloc[0]-1)]+r['Return year'].tolist())
            for name,returns in series.items():
                first=np.flatnonzero(returns.notna().to_numpy())
                vals[name]=np.nan
                if len(first):
                    start=int(first[0])
                    vals.loc[vals.index[start]:,name]=curve(returns.iloc[start:])
            st.caption('Each line starts at 100 immediately before its first available return. Later missing years break the cumulative series. Compare cumulative totals only when the series use the same years.')
            end=vals.iloc[-1]; ret=end[colname]/100-1; bench=end['Eligible universe (long)']/100-1
            metriccards([('Observed strategy curve',f'{ret:.1%}' if pd.notna(ret) else 'Incomplete','Cumulative simulated net return'),('Observed benchmark curve',f'{bench:.1%}' if pd.notna(bench) else 'Incomplete','Equal-weight eligible sample; not a market index'),('Observed periods',f'{r.Strategy.notna().sum()} / {len(r)}','Years with a recorded strategy result / selected periods')])
            st.subheader('How the indexed balance changed')
            trend(vals,'Growth of an illustrative 100-point starting balance','Index points (100 = starting balance)')
            st.caption('A line at 120 means the modeled balance is 20% above its starting value; 80 means 20% below. The benchmark is the eligible historical sample, not a stock-market index. A gap indicates unavailable results.')
            st.subheader('Which years drove the overall result?')
            yearly_bars(r.set_index('Return year')[['Strategy','Universe']].rename(columns={'Strategy':'Selected research strategy','Universe':'Eligible sample benchmark'}),'Annual modeled return versus benchmark','Annual change (%)')
            st.caption('Bars above zero are positive periods; below zero are negative periods. One large year can dominate cumulative results. These returns are not forecasts.')
            st.subheader('How many companies were included each year?')
            yearly_bars(r.set_index('Return year')[['Selected','Eligible']].rename(columns={'Selected':'Selected companies','Eligible':'Eligible companies'}),'Historical coverage and portfolio size','Number of companies',pct=False)
            st.caption('The same screening settings can produce different portfolio sizes because historical information and eligibility change.')
            if pd.notna(ret) and pd.notna(bench) and r.Strategy.notna().equals(r.Universe.notna()):st.write(f'This strategy {"beat" if ret>bench else "trailed" if ret<bench else "matched"} the sample benchmark by **{abs(ret-bench)*100:.1f} percentage points** over this particular period.')
            if r.Strategy.isna().any():st.warning('Some selected periods had no portfolio or missing return records. The chart starts at the first recorded period and stops compounding after any later gap; unavailable years are not filled in. See the annual results below.')
            if comp:
                st.subheader('Which example performed better in this sample?')
                result=pd.DataFrame({'Example':list(comp),'Total return':[end[k]/100-1 for k in comp]})
                show_bar(result,'Total return','Example','Historical example comparison',pct=True,unit='Total historical return (%)')
                if result['Total return'].notna().all() and len(comp)==2 and list(comp.values())[0].notna().equals(list(comp.values())[1].notna()):
                    best=result.sort_values('Total return',ascending=False).iloc[0];worst=result.sort_values('Total return').iloc[0]
                    st.write(f'In these years, **{best.Example}** returned {best["Total return"]:.1%}; **{worst.Example}** returned {worst["Total return"]:.1%}. Better returns in this sample do not establish a universally effective strategy.')
                st.caption('Different ratio requirements may create different eligible cohorts. These are retrospective comparisons, not investment recommendations.')
            st.subheader('What happened each year?')
            st.dataframe(r.style.format({'Strategy':'{:.2%}','Universe':'{:.2%}'},na_rep='—'),hide_index=True,width='stretch')
            st.subheader('Historical portfolios')
            st.dataframe(mem.style.format({'Score':'{:.1f}','Underlying return':'{:.2%}'},na_rep='—'),hide_index=True,width='stretch',height=360)
            st.download_button('Download historical returns',r.to_csv(index=False),'backtest.csv')
            st.download_button('Download historical portfolio members',mem.to_csv(index=False),'backtest-members.csv')
            st.caption('A simplified annually rebalanced equal-exposure model: long returns equal average source price changes less costs; short returns invert price changes less modeled costs. The account cannot go below zero in the chart; real short losses may exceed initial exposure. No intrayear margin calls, recalls, market impact or taxes. Sample built using full-period coverage, creating survivor bias. Historical sources may contain restatements or outliers; filing dates are unknown. No current market prediction.')
st.divider()
st.caption('EQUITY ACADEMY · classroom research • fixed historical dataset • no live market requests')
