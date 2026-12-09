"""Pure historical research calculations. No quotes or network calls."""
import math
import numpy as np
import pandas as pd

def div(a,b): return a / b.where(b>0)
def snapshot(data,year,start_year=None):
    """Use only statements in the explicitly selected historical window."""
    if start_year is not None:
        if start_year>year: raise ValueError('Start year must not exceed end year')
        data=data.loc[(data.Year>=start_year)&(data.Year<=year)]
    s=data[data.Year==year].set_index('Ticker').copy()
    prior=data[data.Year==year-1].set_index('Ticker').reindex(s.index)
    earlier=data[data.Year==year-2].set_index('Ticker').reindex(s.index)
    a=s.total_assets; cap=s.market_cap
    ev=cap+s.total_debt-s.cash
    s['STA']=div(s.net_income-s.cfo,a)
    s['SNOA']=div(a-s.cash-(s.liabilities-s.total_debt),a)
    s['Z']=1.2*div(s.current_assets-s.current_liab,a)+1.4*div(s.retained,a)+3.3*div(s.ebit,a)+.6*div(cap,s.liabilities)+.999*div(s.sales,a)
    s['BTM']=div(s.equity,cap); s['EY']=div(s.ebit,ev)
    s['P/E']=div(cap,s.net_income); s['E/P']=div(s.net_income,cap)
    s['P/B']=div(cap,s.equity); s['CFY']=div(s.cfo,cap)
    s['FCFY']=div(s.fcf,cap)
    s['GPA']=div(s.gross_profit,a); s['CFOA']=div(s.cfo,a)
    s['ROA']=div(s.net_income,a); s['ROE']=div(s.net_income,s.equity)
    s['ROC']=div(s.ebit,a-s.current_liab)
    s['Margin']=div(s.ebit,s.sales); s['Gross margin']=div(s.gross_profit,s.sales)
    s['Debt ratio']=div(s.total_debt,a); s['Current ratio']=div(s.current_assets,s.current_liab)
    s['Cash conversion']=div(s.cfo,s.net_income)
    s['Asset growth']=div(a,prior.total_assets)-1
    s['Revenue growth']=div(s.sales,prior.sales)-1
    s['Margin growth']=s['Gross margin']-div(prior.gross_profit,prior.sales)
    s['ROA change']=s.ROA-div(prior.net_income,prior.total_assets)
    s['Sales yield']=div(s.sales,cap); s['EBITDA yield']=div(s.ebit+s.dep.abs(),ev)
    def flag(x,y,op):
        return op(x,y).astype(float).where(x.notna() & (y.notna() if isinstance(y,pd.Series) else True))
    roa=div(s.net_income,prior.total_assets)
    proa=div(prior.net_income,earlier.total_assets)
    checks=pd.DataFrame({'Positive earnings':flag(roa,0,lambda x,y:x>y),
        'Positive operating cash':flag(s.cfo,0,lambda x,y:x>y),
        'Improving ROA':flag(roa,proa,lambda x,y:x>y),
        'Cash above profit':flag(s.cfo,s.net_income,lambda x,y:x>y),
        'Lower debt leverage':flag(div(s.lt_debt,(a+prior.total_assets)/2),div(prior.lt_debt,(prior.total_assets+earlier.total_assets)/2),lambda x,y:x<y),
        'Improved liquidity':flag(s['Current ratio'],div(prior.current_assets,prior.current_liab),lambda x,y:x>y),
        'No net share issuance (proxy)':flag(s.issuance,0,lambda x,y:x<=y),
        'Improved gross margin':flag(s['Gross margin'],div(prior.gross_profit,prior.sales),lambda x,y:x>y),
        'Improved turnover':flag(div(s.sales,prior.total_assets),div(prior.sales,earlier.total_assets),lambda x,y:x>y)},index=s.index)
    s['F-score']=checks.sum(axis=1,min_count=9)
    n=checks.notna().sum(axis=1)
    s['Quality checks']=checks.sum(axis=1,min_count=1)/n.where(n>=4)
    s['Checks available']=n
    # Beneish 8-variable model, with line-item approximations noted in guide.
    dsri=div(div(s.receivables,s.sales),div(prior.receivables,prior.sales))
    gmi=div(div(prior.gross_profit,prior.sales),s['Gross margin'])
    aqi=div(1-div(s.current_assets+s.ppe,a),1-div(prior.current_assets+prior.ppe,prior.total_assets))
    sgi=div(s.sales,prior.sales)
    depi=div(div(prior.dep.abs(),prior.dep.abs()+prior.ppe),div(s.dep.abs(),s.dep.abs()+s.ppe))
    sgai=div(div(s.sga.abs(),s.sales),div(prior.sga.abs(),prior.sales))
    lvgi=div(div(s.current_liab+s.lt_debt,a),div(prior.current_liab+prior.lt_debt,prior.total_assets))
    s['M-score']=-4.84+.92*dsri+.528*gmi+.404*aqi+.892*sgi+.115*depi-.172*sgai+4.679*s.STA-.327*lvgi
    # Trailing multi-year measures use only fiscal years at or before the signal year.
    # Require every observation in the consecutive window; never fill missing years.
    for n in range(2,6):
        rows=[data[data.Year==year-i].set_index('Ticker').reindex(s.index) for i in range(n)]
        for name,num,den in [('average ROA','net_income','total_assets'),('average gross margin','gross_profit','sales'),('average STA',None,'total_assets'),('average CFOA','cfo','total_assets')]:
            vals=pd.concat([div(r[num] if num else r.net_income-r.cfo,r[den]) for r in rows],axis=1)
            s[f'{n}Y {name}']=vals.mean(axis=1).where(vals.notna().sum(axis=1)==n)
        sales=pd.concat([r.sales.where(r.sales>0) for r in rows],axis=1)
        s[f'{n}Y revenue CAGR']=(sales.iloc[:,0]/sales.iloc[:,-1])**(1/(n-1))-1
        s[f'{n}Y revenue CAGR']=s[f'{n}Y revenue CAGR'].where(sales.notna().sum(axis=1)==n)
        if n>=3:
            margins=pd.concat([div(r.gross_profit,r.sales) for r in rows],axis=1)
            s[f'{n}Y margin variability']=margins.std(axis=1,ddof=0).where(margins.notna().sum(axis=1)==n)
    for m in ['PMAN','PFD','MS','MG','MaxMargin','Long-term profitability']: s[m]=np.nan
    return s.replace([np.inf,-np.inf],np.nan)

def peer_reference(frame, metric):
    """Mean of the recorded industry, using the cohort mean for small groups."""
    x=frame[metric]
    g=frame.groupby('Industry',dropna=False)[metric]
    n=g.transform('count')
    use_industry=(n>=3) & frame.Industry.notna()
    return g.transform('mean').where(use_industry,x.mean()),n,use_industry

def rank_screen(s,rules,cut=0,pct=15,gate='STA',gate_high=False,thresholds=None,coverage=100,demean=False,gate_demean=False):
    if not rules: raise ValueError('Select at least one ranking signal')
    thresholds=thresholds or {}
    valid=s[list(rules)].notna().mean(axis=1)*100>=coverage
    if cut: valid &= s[gate].notna()
    for m,(high,value) in thresholds.items():
        valid &= s[m].notna() & (s[m]>=value if high else s[m]<=value)
    eligible=s.loc[valid].copy()
    n_remove=math.floor(len(eligible)*cut/100)
    eligible['Gate comparison']=eligible[gate]
    if gate_demean:
        eligible['Gate comparison']=eligible[gate]-peer_reference(eligible,gate)[0]
    stage=eligible.sort_index().sort_values('Gate comparison',ascending=not gate_high,kind='stable').head(len(eligible)-n_remove).copy() if cut else eligible.copy()
    scores=[]
    for m,(high,w) in rules.items():
        x=stage[m]
        if demean:
            x=x-peer_reference(stage,m)[0]
        stage[m+' adjusted']=x
        stage[m+' fit']=x.rank(pct=True,ascending=high)*100
        scores.append(stage[m+' fit'].fillna(0)*w)
    stage['Score']=(sum(scores)/sum(w for _,w in rules.values())).round(10)  # stable ties under proportional weight changes
    stage=stage.sort_index().sort_values('Score',ascending=False,kind='stable')
    stage['Rank']=np.arange(1,len(stage)+1)
    final=stage.head(math.ceil(len(stage)*pct/100)).copy()
    return eligible,stage,final

def backtest(data,years,short,cfg,sectors=None,cost_bp=0,borrow_pct=0,history_length=None):
    records=[]; holdings=[]
    for y in years:
        s=snapshot(data,y,start_year=y-history_length+1 if history_length else None)
        if sectors: s=s[s.Sector.isin(sectors)]
        e,stage,f=rank_screen(s,**cfg)
        # One extra year of lag: fiscal-year y signals, y+1->y+2 source price change.
        r=data[data.Year==y+1].set_index('Ticker').forward_return
        returns=r.reindex(f.index); base=r.reindex(e.index)
        net=(-1 if short else 1)*returns.mean()-2*cost_bp/10000-(borrow_pct/100 if short else 0) if len(returns) and returns.notna().all() else np.nan
        benchmark=base.mean() if len(base) and base.notna().all() else np.nan
        records.append({'Signal year':y,'Return year':y+2,'Selected':len(f),'Eligible':len(e),'Missing':int(returns.isna().sum()),'Benchmark missing':int(base.isna().sum()),'Strategy':net,'Universe':benchmark})
        holdings.append(f[['Company','Sector','Score','Rank']].assign(**{'Signal year':y,'Underlying return':returns}).reset_index())
    return pd.DataFrame(records),pd.concat(holdings,ignore_index=True)
def curve(returns,initial=100):
    vals=[float(initial)]
    for r in returns:
        vals.append(max(0,vals[-1]*(1+r)) if pd.notna(r) and pd.notna(vals[-1]) else np.nan)
    return vals
