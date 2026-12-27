import pandas as pd, numpy as np, zipfile, glob, json
frames=[]
for f in sorted(glob.glob('data/DAT_ASCII_UDXUSD_M1_*.zip')):
    z=zipfile.ZipFile(f); n=[x for x in z.namelist() if x.endswith('.csv')][0]
    df=pd.read_csv(z.open(n),sep=';',header=None,names=['ts','o','h','l','c','v']); frames.append(df)
d=pd.concat(frames); d['ts']=pd.to_datetime(d.ts,format='%Y%m%d %H%M%S')
d=d[d.ts<='2025-06-30 23:59:59'].copy()
print("rows raw",len(d),"dups",int(d.ts.duplicated().sum()))
d=d.drop_duplicates('ts',keep='first').sort_values('ts')
# ET local -> UTC -> server UTC+2 naive
et=d.ts.dt.tz_localize('America/New_York',ambiguous='NaT',nonexistent='NaT')
print("ambiguous/nonexistent dropped",int(et.isna().sum()))
d=d[et.notna()].copy()
d['srv']=et[et.notna()].dt.tz_convert('UTC').dt.tz_localize(None)+pd.Timedelta(hours=2)
d=d.set_index('srv').sort_index()
print("srv range",d.index.min(),d.index.max(),"rows",len(d))
# coverage: expected weekday minutes in signal window 07-18 server
wd=d[(d.index.weekday<5)]
print("weekday rows",len(wd))
by_year=d.groupby(d.index.year).size(); print(by_year.to_dict())
h1=pd.DataFrame({'o':d.o.resample('1h').first(),'h':d.h.resample('1h').max(),
                 'l':d.l.resample('1h').min(),'c':d.c.resample('1h').last(),
                 'n':d.c.resample('1h').count()}).dropna()
h1=h1[h1.n>=30]
print("DXY H1",len(h1),h1.index.min(),h1.index.max())
# missing H1 in signal window weekdays 2019-02..2025-06
cal=pd.date_range('2019-02-01','2025-06-30 23:00',freq='1h')
cal=cal[(cal.weekday<5)&(cal.hour>=7)&(cal.hour<=17)]
missing=[t for t in cal if t not in h1.index]
print("signal-window weekday H1 expected",len(cal),"missing",len(missing),
      "missing by year",pd.Series([t.year for t in missing]).value_counts().sort_index().to_dict())
h1.to_pickle('dxy_h1.pkl'); d.to_pickle('dxy_m1_srv.pkl')
g=pd.read_pickle('/home/hatch/workspace/h1_intraday/h1.pkl'); gi=g.copy(); gi.index=gi.index.tz_localize(None)
rd=np.log(h1.c).diff(); rg=np.log(gi.c).diff()
for lag in range(-2,3):
    j=pd.concat([rd.rename('d'),rg.shift(lag).rename('g')],axis=1).dropna()
    print(f"corr DXY t vs gold t{lag:+d}h {j.corr().iloc[0,1]:.3f} n={len(j)}")
# event check
for day in ['2022-11-10','2023-07-12','2024-08-14']:
    seg=d.loc[day+' 12:00':day+' 18:00']; r=(seg.c-seg.o).abs()
    print(day,"DXY biggest srv minutes",[str(t.time()) for t in r.nlargest(3).index],"rows12-18",len(seg))
