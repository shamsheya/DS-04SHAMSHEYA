# Traffic Congestion Prediction & Route Optimization (DS-04)

A web app for viewing traffic conditions, finding routes and predicting travel times (ETA) in Bangalore.

Replica of [SUMITSINGH25135/traffic-congestion-prediction](https://github.com/SUMITSINGH25135/traffic-congestion-prediction) by Sumit Singh, whose README states the MIT License. It was adapted to run on Windows, with or without a TomTom key.

## Features

| Feature | With TomTom key | Without key |
|---|---|---|
| Map | TomTom map | OpenStreetMap tiles |
| Place search | TomTom Search | Bangalore ward names |
| Click-for-traffic | Live speeds | Historical ward-level speed estimate |
| Route | Traffic-aware road route from TomTom | Ward-to-ward path (Dijkstra or A*), not road geometry |
| Incidents | Live incidents | Not available (the app says so) |
| AI ETA | Random Forest | Random Forest |

Without a key, results are labelled **Historical Estimate (Not Live)**.

The AI ETA works only inside Bangalore and only on weekdays, because the dataset has weekday trips only.

### What the original does not contain

The original README mentions XGBoost, LSTM, Dijkstra, A* and Leaflet. None of them exist in its source code: it has one Random Forest model, TomTom's routing API and the TomTom map SDK. Here, Dijkstra and A* were added for the no-key fallback. XGBoost, LSTM and Leaflet are **not** implemented.

## Model

Random Forest (50 trees, depth 15) trained on 818,262 rows of hourly ward-to-ward travel times. Held-out 20% test: **R² 0.94, MAE 212 seconds**. (The original README claims 0.97.)

## Technologies

React 19, TomTom Web SDK, Node.js, Express 5, Python, FastAPI, scikit-learn, pandas, GeoPandas.

## Architecture

```
Browser (3000) --> Express backend (5000) --> TomTom APIs        (key set)
       |                      \-------------> ML service /fallback (no key)
       \--> ML service (8000) /predict

traffic-frontend/   React app
traffic-backend/    Express API
traffic-ml/         app.py (API), train_model.py, fallback.py, dataset
run.bat             setup and start
```

## Run

Requires Windows, Node.js (tested with 24) and Python with the `py` launcher (tested with 3.14).

```bat
git clone https://github.com/shamsheya/DS-04SHAMSHEYA.git
cd DS-04SHAMSHEYA
run.bat
```

Or double-click `run.bat`. The first run installs dependencies and trains the model (about 205 MB, not in git). Close the three minimized service windows to stop.

- App: http://localhost:3000 (routing: http://localhost:3000/route)
- Backend health: http://localhost:5000/api/health
- ML API docs: http://127.0.0.1:8000/docs

### Start services manually

```bat
cd traffic-ml
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe train_model.py
.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000
```

In two more terminals, run `npm ci` and `npm start` in `traffic-backend` and in `traffic-frontend`.

## TomTom API key (optional)

1. Create a key at https://developer.tomtom.com.
2. Copy `.env.example` to `.env` in both `traffic-backend` and `traffic-frontend`.
3. Set `TOMTOM_API_KEY` in the first and `REACT_APP_TOMTOM_API_KEY` in the second.
4. Restart the app.

`.env` files are ignored by git. The frontend key is visible in the browser, so restrict it by domain in the TomTom dashboard. The live TomTom mode has not been tested in this copy because no key was available.

## Deploy online (Render)

`render.yaml` describes all three services on Render's free plan.

1. Sign in at https://dashboard.render.com with GitHub.
2. Choose **New > Blueprint** and select this repository.
3. Check the three services and apply. The ML service takes longest because it trains the model during the build.
4. Open the URL of **ds04-traffic-app**.

For live traffic, add `TOMTOM_API_KEY` to `ds04-traffic-backend` and `REACT_APP_TOMTOM_API_KEY` to `ds04-traffic-app` under **Environment**, then redeploy both.

Things to know:

- Free services sleep after 15 minutes without visitors. The first request afterwards can take a minute or more.
- The free plan has 512 MB of memory. The model uses about 400 MB on its own, so if the ML service restarts with an out-of-memory error, move that service to a larger plan.
- The backend and ML APIs are public and have no login or rate limit. With a TomTom key set, visitors use up your TomTom quota.

## Troubleshooting

- **Port in use:** ports 3000, 5000 and 8000 must be free. Find the owner with `netstat -ano | findstr :5000`.
- **"Historical data service is not running":** wait for the ML window to finish loading, or check it for errors.
- **"Model failed to load":** run `train_model.py`, then restart the ML service.
- **UnicodeEncodeError in `test.py` or `test_model.py`:** run `set PYTHONUTF8=1` first.
- **"Prediction not available":** choose places inside Bangalore, on a weekday.
- **Repeated 401 errors in the browser console without a key:** the TomTom SDK is asking for its copyright text. They are harmless.
