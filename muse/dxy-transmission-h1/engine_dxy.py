import json
import numpy as np, pandas as pd

m = pd.read_pickle('/home/hatch/workspace/h1_intraday/m1.pkl')   # gold M1, server UTC+2 labelled tz UTC
h1 = pd.read_pickle('/home/hatch/workspace/h1_intraday/h1.pkl')  # gold H1
dxy = pd.read_pickle('dxy_h1.pkl')                               # DXY H1 server naive
gi = h1.copy(); gi.index = gi.index.tz_localize(None)

def prep_dxy(shift_h=0):
    d = dxy.copy()
    if shift_h: d.index = d.index + pd.Timedelta(hours=shift_h)
    d['hh20'] = d.h.shift(1).rolling(20).max()
    d['ll20'] = d.l.shift(1).rolling(20).min()
    d['prev_gap_h'] = d.index.to_series().diff().dt.total_seconds()/3600
    return d

def run(capital, stress=0.0, placebo=False, lock=True):
    d = prep_dxy(24 if placebo else 0)
    bal=capital; peak=capital; trades=[]; locked=False
    day=None; day_start=capital; traded=False; day_stopped=False
    idx=gi.index
    for i in range(60,len(gi)-1):
        t=idx[i]
        if t < pd.Timestamp('2019-02-01'): continue
        dd=t.date()
        if dd!=day: day=dd; day_start=bal; traded=False; day_stopped=False
        if locked or traded or day_stopped: continue
        if not (7<=t.hour<=17) or t.weekday()>=5: continue
        if t not in d.index: continue
        dr=d.loc[t]
        if pd.isna(dr.hh20) or dr.prev_gap_h>3: continue
        imp_up = dr.c>dr.hh20; imp_dn = dr.c<dr.ll20
        if not (imp_up or imp_dn): continue
        buy = imp_dn  # opposite direction
        row=gi.iloc[i]
        entry_t=t+pd.Timedelta(hours=1)
        et=pd.Timestamp(entry_t,tz='UTC')
        seg0=m.loc[et:et+pd.Timedelta(minutes=4)]
        if len(seg0)==0: continue
        e0=seg0.iloc[0]
        entry=e0.open_a if buy else e0.open_b
        spread=e0.open_a-e0.open_b
        sl=row.swing_lo5 if buy else row.swing_hi5
        dist=(entry-sl) if buy else (sl-entry)
        if dist<0.5*row.atr or dist>2.5*row.atr or dist<=0: continue
        tp=entry+2*dist if buy else entry-2*dist
        lots=min(np.floor((0.0035*bal/(dist*100))/0.01)*0.01,0.10)
        if lots<0.01: continue
        oz=lots*100; risk_pct=dist*oz/bal*100
        end_t=pd.Timestamp(dd,tz='UTC')+pd.Timedelta(hours=22)
        seg=m.loc[et:end_t-pd.Timedelta(minutes=1)]
        exit_px,reason=None,'time'; adverse=0.0
        for ts,r in seg.iterrows():
            if buy:
                if r.low_b<=sl: exit_px,reason=min(sl,r.open_b),'SL'; break
                if r.high_b>=tp: exit_px,reason=tp,'TP'; break
                adverse=min(adverse,r.low_b-entry)
            else:
                if r.high_a>=sl: exit_px,reason=max(sl,r.open_a),'SL'; break
                if r.low_a<=tp: exit_px,reason=tp,'TP'; break
                adverse=min(adverse,entry-r.high_a)
        if exit_px is None:
            last=m.loc[:end_t].iloc[-1]
            exit_px=last.close_b if buy else last.close_a
        pnl_oz=(exit_px-entry) if buy else (entry-exit_px)
        pnl=pnl_oz*oz-stress*oz
        bal+=pnl; peak=max(peak,bal)
        dd_pct=(peak-bal)/peak*100; day_dd=(day_start-bal)/day_start*100
        trades.append(dict(date=str(dd),dir='buy' if buy else 'sell',entry=entry,sl=sl,tp=tp,
            dist=dist,spread=spread,cost_r=(spread+stress)/dist,lots=round(lots,2),
            risk_pct=risk_pct,pnl=pnl,r=pnl/(dist*oz),reason=reason,bal=bal,dd=dd_pct,day_dd=day_dd))
        traded=True
        if lock and dd_pct>=8.0: locked=True
        if day_dd>=2.5: day_stopped=True
    return trades,bal,locked

YEARS=(pd.Timestamp('2025-06-30')-pd.Timestamp('2019-02-01')).days/365.25
def stats(trades,capital,bal):
    if not trades: return dict(trades=0)
    df=pd.DataFrame(trades)
    wins=df[df.pnl>0].pnl.sum(); losses=-df[df.pnl<0].pnl.sum()
    df['year']=pd.to_datetime(df.date).dt.year
    by=df.groupby('year').agg(n=('pnl','size'),sumR=('r','sum'),meanR=('r','mean')).round(3)
    rng=np.random.default_rng(42)
    boot=rng.choice(df.r.values,size=(10000,len(df)),replace=True).mean(axis=1)
    return dict(trades=len(df),trades_per_year=round(len(df)/YEARS,1),
        net_pct=round((bal/capital-1)*100,2),
        ann_pct=round(((bal/capital)**(1/YEARS)-1)*100,2),
        PF=round(wins/losses,3) if losses else None,
        win_pct=round((df.pnl>0).mean()*100,1),
        sumR=round(df.r.sum(),2),R_per_year=round(df.r.sum()/YEARS,2),
        meanR=round(df.r.mean(),4),
        ci95=[round(float(np.percentile(boot,2.5)),4),round(float(np.percentile(boot,97.5)),4)],
        max_dd_close=round(df.dd.max(),2),max_day_dd=round(df.day_dd.max(),2),
        risk_max=round(df.risk_pct.max(),3),dist_med=round(df.dist.median(),2),
        spread_med=round(df.spread.median(),3),cost_r_med=round(df.cost_r.median(),4),
        reasons=df.reason.value_counts().to_dict(),
        by_year={str(k):v for k,v in by.to_dict('index').items()})

if __name__=='__main__':
    out={}
    for arm,pl in [('hyp',False),('placebo',True)]:
        for cap in (10000,25000,50000):
            for stress in (0.0,0.6):
                tr,bal,locked=run(cap,stress,placebo=pl)
                s=stats(tr,cap,bal); s['locked']=locked
                out[f'{arm}_{cap}_{stress}']=s
                pd.DataFrame(tr).to_csv(f'trades_{arm}_{cap}_{stress}.csv',index=False)
                print(arm,cap,stress,json.dumps(s,default=str))
    json.dump(out,open('results.json','w'),indent=1,default=str)
