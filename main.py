import os,hmac
from typing import List,Optional
from fastapi import FastAPI,Header,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel,Field
app=FastAPI(title="WTI Signal Engine - Signal Only")
origins=[x.strip() for x in os.getenv("CORS_ORIGINS","*").split(",") if x.strip()]
app.add_middleware(CORSMiddleware,allow_origins=origins,allow_methods=["GET","POST"],allow_headers=["*"])
state={"symbol":"WTI-REFERENCE","timeframe":"M5","signal":"WAIT","reason":"NO DATA","price":None,"ema20":None,"ema50":None,"rsi14":None,"atr14":None,"entry":None,"sl":None,"tp":None,"updated_at":None}
class Candle(BaseModel):
 time:int; open:float; high:float; low:float; close:float; volume:Optional[float]=0
class Payload(BaseModel):
 symbol:str="WTI-REFERENCE"; timeframe:str="M5"; candles:List[Candle]=Field(min_length=60,max_length=1000)
def ema(v,n):
 k=2/(n+1); x=v[0]
 for a in v[1:]: x=a*k+x*(1-k)
 return x
def rsi(v,n=14):
 d=[v[i]-v[i-1] for i in range(1,len(v))]; g=sum(max(x,0) for x in d[-n:])/n; l=sum(max(-x,0) for x in d[-n:])/n
 return 100 if l==0 and g>0 else (50 if l==0 else 100-100/(1+g/l))
def atr(c,n=14):
 tr=[]
 for i in range(1,len(c)):
  a,b=c[i],c[i-1]; tr.append(max(a.high-a.low,abs(a.high-b.close),abs(a.low-b.close)))
 return sum(tr[-n:])/n
@app.get("/health")
def health(): return {"ok":True,"service":"signal-only"}
@app.get("/api/status")
def status(): return state
@app.post("/api/ingest")
def ingest(p:Payload,x_ingest_token:str=Header(default="")):
 secret=os.getenv("INGEST_TOKEN","")
 if not secret or not hmac.compare_digest(x_ingest_token,secret): raise HTTPException(401,"Invalid ingest token")
 if p.timeframe!="M5": raise HTTPException(400,"M5 only")
 c=sorted(p.candles,key=lambda x:x.time); v=[x.close for x in c]; e20,e50=ema(v,20),ema(v,50); rv,av=rsi(v),atr(c); last=c[-1]
 sig="WAIT"; reason="Mixed or weak conditions"; sl=tp=entry=None
 if e20>e50 and last.close>e20 and rv>=55:
  sig="BUY"; reason="EMA20 > EMA50, close > EMA20, RSI >= 55"; entry=last.close; sl=round(entry-1.5*av,5); tp=round(entry+3*av,5)
 elif e20<e50 and last.close<e20 and rv<=45:
  sig="SELL"; reason="EMA20 < EMA50, close < EMA20, RSI <= 45"; entry=last.close; sl=round(entry+1.5*av,5); tp=round(entry-3*av,5)
 state.update(symbol=p.symbol,timeframe="M5",signal=sig,reason=reason,price=last.close,ema20=round(e20,5),ema50=round(e50,5),rsi14=round(rv,2),atr14=round(av,5),entry=entry,sl=sl,tp=tp,updated_at=last.time)
 return {"accepted":True,"signal":sig,"reason":reason}
