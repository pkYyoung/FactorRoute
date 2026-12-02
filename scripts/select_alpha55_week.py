"""Frozen Alpha 55 weekly selection; quotes stop at the requested signal."""
import sys, importlib, json, hashlib, argparse
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from factorcode.data.factors import BetaFactor
ref = importlib.import_module('experiments.weekly.2026-11-09.research.data_coverage.run')
common = importlib.import_module('experiments.weekly.2026-11-09.research.strategy_comparison.run')

def main():
    import yfinance as yf
    import exchange_calendars as xcals
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', required=True, type=Path)
    parser.add_argument('--offline', action='store_true', help='Require an existing quotes.csv')
    parser.add_argument('--out', type=Path, help='Override local output directory')
    args = parser.parse_args()
    config_path = args.config.resolve()
    cfg = json.loads(config_path.read_text())
    signal = pd.Timestamp(cfg['signal_date'])
    week = pd.Timestamp(cfg['week'])
    cal = xcals.get_calendar('XNYS')
    sessions = cal.sessions_in_range(week-pd.Timedelta(days=7), week-pd.Timedelta(days=1))
    if week.dayofweek != 0 or signal != sessions[-1]:
        raise ValueError('Signal must be the last XNYS session before the holding week')
    if cfg['weights'] != {'RSTR': .2, 'HALPHA': .55, 'RESIDUAL_VOL': -.15, 'HBETA': -.05, 'PEER21': .05}:
        raise ValueError('This entry point uses the frozen Alpha 55 weights')
    out = (ROOT / (args.out or Path(cfg['output']))).resolve()
    if not out.is_relative_to(ROOT/'outputs/weekly'):
        raise ValueError('Selection output must stay under local outputs/weekly/')
    out.mkdir(parents=True, exist_ok=True)
    universe_path = ROOT / cfg['universe']
    previous_path = ROOT / cfg['previous_selection']
    pool = pd.read_csv(universe_path, dtype={'CIK':str})
    if pool[['code','CIK','company','sector']].isna().any().any() or pool.code.duplicated().any():
        raise ValueError('Invalid frozen universe')
    codes = sorted(set(pool.code) | {'SPY'})
    yf.set_tz_cache_location(str(out/'cache'))
    path = out/'quotes.csv'
    if not path.exists():
        if args.offline:
            raise FileNotFoundError(path)
        parts=[]
        for i in range(0,len(codes),70):
            parts.append(yf.download(codes[i:i+70],start=cfg['download_start'],end=str((signal+pd.Timedelta(days=1)).date()),auto_adjust=False,actions=True,progress=False,threads=8))
            print('Downloaded',min(i+70,len(codes)),flush=True)
        pd.concat(parts,axis=1).to_csv(path)
    bars=pd.read_csv(path,header=[0,1],index_col=0,parse_dates=True)
    missing=[c for c in codes if c not in bars['Adj Close'] or bars['Adj Close'][c].isna().all()]
    if missing and args.offline:
        raise ValueError('Missing offline symbols: '+', '.join(missing))
    for c in missing:
        retry=yf.download(c,start=cfg['download_start'],end=str((signal+pd.Timedelta(days=1)).date()),auto_adjust=False,actions=True,progress=False,threads=False)
        if retry.empty: raise ValueError('Quote download failed: '+c)
        for column in retry.columns: bars[column]=retry[column].reindex(bars.index)
    if missing: bars.to_csv(path)
    p=bars['Adj Close'].loc[:signal]
    expected = cal.sessions_in_range(cfg['download_start'], signal)
    if p.index.duplicated().any() or not p.index.equals(expected):
        raise ValueError('Quotes must match all XNYS sessions through the signal date')
    if len(p)<274 or not np.isfinite(p.SPY.tail(274)).all() or not p.SPY.tail(274).gt(0).all():
        raise ValueError('Incomplete benchmark factor window')
    adv=(bars.Close*bars.Volume).reindex(p.index).tail(20)
    pool['adv20']=pool.code.map(adv.mean().where(adv.count()==20))
    valid = (np.isfinite(p.tail(274)) & p.tail(274).gt(0)).all()
    pool['eligible']=pool.code.map(valid).eq(True)&pool.adv20.ge(1e7)&pool.code.map(bars.Volume.loc[signal]).gt(0)
    pool.to_csv(out/'pool.csv',index=False)
    if pool.eligible.mean()<.95: raise ValueError('Coverage below 95%')
    s=pool[pool.eligible].sort_values(['adv20','code'],ascending=[False,True]).drop_duplicates('CIK').sort_values('code').set_index('code')
    f=ref.scores(p,p.SPY.pct_change(fill_method=None),len(p)-1,s.index.tolist())
    y=p[s.index].pct_change(fill_method=None).tail(252).to_numpy(); x=p.SPY.pct_change(fill_method=None).tail(252).to_numpy(); w=BetaFactor.W_HBETA
    residual=y-f.HALPHA.to_numpy()-x[:,None]*f.HBETA.to_numpy()
    sigma=np.sqrt(w@(residual-(w@residual)/w.sum())**2/w.sum())
    recent=p[s.index].iloc[-1]/p[s.index].iloc[-22]-1
    peer=common.relative_peers(recent,s.sector)
    z=common.standardize
    s['score']=.2*z(f.RSTR)+.55*z(f.HALPHA)-.15*z(pd.Series(sigma,index=s.index))-.05*z(f.HBETA)+.05*z(peer)
    if not np.isfinite(s.score).all():
        raise ValueError('Nonfinite universe score')
    s=s.reset_index().sort_values(['score','code'],ascending=[False,True]); s['rank']=np.arange(1,len(s)+1)
    old=pd.read_csv(previous_path)
    if old.date.nunique()!=1 or pd.Timestamp(old.date.iloc[0])>=signal or old.code.duplicated().any() or len(old)!=10:
        raise ValueError('Invalid previous selection')
    priority=s[(s['rank']<=15)&s.code.isin(old.code)]
    chosen=[]; counts={}
    for row in pd.concat([priority,s]).drop_duplicates('code').itertuples():
        if counts.get(row.sector,0)<3:
            chosen.append(row.code); counts[row.sector]=counts.get(row.sector,0)+1
        if len(chosen)==10:break
    result=s[s.code.isin(chosen)].sort_values('rank').copy()
    result['date']=str(signal.date()); result['target_weight']=.1
    result['status']=np.where(result.code.isin(old.code),'retained','added')
    result=result[['date','code','company','sector','score','rank','target_weight','status']]
    if (len(result)!=10 or result.company.isna().any() or not np.isfinite(result.score).all()
            or result.sector.value_counts().max()>3 or not np.isclose(result.target_weight.sum(),1.)
            or s[s.code.isin(chosen)].CIK.duplicated().any()):
        raise ValueError('Invalid target portfolio')
    result.to_csv(out/'selected.csv',index=False)
    s.to_csv(out/'ranking.csv',index=False)
    inputs = [config_path, universe_path, previous_path, Path(__file__).resolve(),
        Path(ref.__file__), Path(common.__file__), ROOT/'factorcode/data/factors.py']
    manifest = {'computed_utc':datetime.now(timezone.utc).isoformat(),'source':'Yahoo Finance via yfinance '+yf.__version__,
        'signal_date':str(signal.date()), 'week':cfg['week'], 'calendar':'XNYS verified',
        'software':{'numpy':np.__version__, 'pandas':pd.__version__, 'exchange_calendars':xcals.__version__},
        'quotes_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'inputs_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
        'universe_basis':cfg['universe_basis'], 'securities':len(pool), 'eligible_securities':int(pool.eligible.sum()),
        'eligible_companies':len(s),'removed':sorted(set(old.code)-set(result.code))}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(result.to_string(index=False));print('Removed:',sorted(set(old.code)-set(result.code)))

if __name__=='__main__':main()
