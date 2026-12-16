"""Download real adjusted-close ETF prices from Yahoo Finance (no API key).

Holdings: SPY, QQQ, XLF, XLE, TLT, GLD, EEM.
Factor proxies: MKT=SPY, SMB=IWM-SPY, HML=IWD-IWF, MOM=MTUM-SPY.
"""
import json, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from portfolio_risk_dashboard.data import ASSETS, DEFAULT_WEIGHTS

ROOT=Path(__file__).resolve().parents[1]
TICKERS=ASSETS+["IWM","IWD","IWF","MTUM"]

def download(ticker):
    url=f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?range=3y&interval=1d&events=div%2Csplit"
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
    payload=json.loads(urllib.request.urlopen(req,timeout=30).read())
    result=payload["chart"]["result"][0]
    dates=pd.to_datetime(result["timestamp"],unit="s",utc=True).tz_convert("America/New_York").normalize().tz_localize(None)
    adj=result["indicators"]["adjclose"][0]["adjclose"]
    return pd.Series(adj,index=dates,name=ticker).dropna()

def main():
    prices=pd.concat([download(t) for t in TICKERS],axis=1).dropna().sort_index()
    # Keep a clean three-year research sample ending at latest common close.
    prices=prices.tail(756)
    rets=prices.pct_change().dropna()
    factors=pd.DataFrame({
        "MKT":rets["SPY"],
        "SMB":rets["IWM"]-rets["SPY"],
        "HML":rets["IWD"]-rets["IWF"],
        "MOM":rets["MTUM"]-rets["SPY"],
    })
    data=ROOT/"data"; data.mkdir(exist_ok=True)
    prices[ASSETS].rename_axis("date").round(4).to_csv(data/"sample_prices.csv")
    factors.rename_axis("date").round(6).to_csv(data/"sample_factors.csv")
    pd.DataFrame({"asset":list(DEFAULT_WEIGHTS),"weight":list(DEFAULT_WEIGHTS.values())}).to_csv(data/"weights.csv",index=False)
    meta={"source":"Yahoo Finance chart API adjusted close","downloaded_at_utc":datetime.now(timezone.utc).isoformat(),
          "holdings":ASSETS,"factor_proxies":{"MKT":"SPY","SMB":"IWM-SPY","HML":"IWD-IWF","MOM":"MTUM-SPY"},
          "start":str(prices.index.min().date()),"end":str(prices.index.max().date()),"rows":len(prices)}
    (data/"data_metadata.json").write_text(json.dumps(meta,indent=2)+"\n")
    print(meta)

if __name__=="__main__": main()
