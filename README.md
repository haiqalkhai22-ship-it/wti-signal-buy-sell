# WTI Signal Engine Free V1 — SIGNAL ONLY

No MT5 login, no order execution, no auto-close. This is a prototype.

## What it does
- Android PWA dashboard: BUY / SELL / WAIT, price, EMA20/EMA50, RSI14, ATR14, indicative Entry/SL/TP.
- FastAPI backend accepts completed M5 candles at POST /api/ingest.
- Only completed candles should be sent; send at least 60, oldest first.

## Critical limitation
No live provider is connected yet. It will show WAIT / NO DATA until a permitted external WTI feed is connected and posts candles. External WTI reference data may differ from FBS XTIUSD. Infoway advertises WTI intraday OHLCV but requires an API key; check current free entitlement and data redistribution terms before use.

## Render Free deploy
Create GitHub repo and upload `api` folder. On Render create Web Service:
- Root directory: api
- Build: pip install -r requirements.txt
- Start: uvicorn main:app --host 0.0.0.0 --port $PORT
- Environment: INGEST_TOKEN = long random secret; CORS_ORIGINS = your GitHub Pages origin
Render Free sleeps after 15 minutes idle and may take about one minute to wake. Not 24/7 guaranteed.

## GitHub Pages deploy
Upload contents of `app` folder to a public repo root (or use Pages workflow). Edit app.js and set API_BASE_DEFAULT to your Render HTTPS URL. Enable Settings > Pages > Deploy from branch. Open URL in Android Chrome > Add to Home screen.

## Feed adapter
POST `https://YOUR-RENDER-URL/api/ingest`
Header `X-INGEST-TOKEN: <secret>`
Body:
{"symbol":"WTI-REFERENCE","timeframe":"M5","candles":[{"time":1734500000,"open":80.5,"high":80.6,"low":80.4,"close":80.55,"volume":123}]}
Never put the ingest token in the public app or GitHub repo.

## Starter rules (must be tested, not validated)
BUY: EMA20 > EMA50, close > EMA20, RSI >= 55.
SELL: EMA20 < EMA50, close < EMA20, RSI <= 45.
Else WAIT. SL = 1.5 ATR; TP = 2R. Indicative only, no trade execution.
