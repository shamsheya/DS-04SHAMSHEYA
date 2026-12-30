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

Random Forest (50 trees, depth 15) trained on 818,262 rows of hourly ward-to-ward travel times. The trained model is in the repository as `traffic_model.joblib.xz`; run `train_model.py` to retrain it. Held-out 20% test: **R² 0.94, MAE 212 seconds**. (The original README claims 0.97.)

## Technologies

React 19, TomTom Web SDK, Node.js, Express 5, Python, FastAPI, Streamlit, scikit-learn, pandas, GeoPandas.

## Architecture

```
Browser (3000) --> Express backend (5000) --> TomTom APIs        (key set)
       |                      \-------------> ML service /fallback (no key)
       \--> ML service (8000) /predict

traffic-frontend/   React app
traffic-backend/    Express API
traffic-ml/         app.py (Streamlit), api.py (FastAPI), predictor.py,
                    fallback.py, tomtom.py, train_model.py, dataset, trained model
run.bat             setup and start
```

## Run

Requires Windows, Node.js (tested with 24) and Python with the `py` launcher (tested with 3.11 and 3.14).

```bat
git clone https://github.com/shamsheya/DS-04SHAMSHEYA.git
cd DS-04SHAMSHEYA
run.bat
```

Or double-click `run.bat`. The first run installs dependencies. Close the three minimized service windows to stop.

- App: http://localhost:3000 (routing: http://localhost:3000/route)
- Backend health: http://localhost:5000/api/health
- ML API docs: http://127.0.0.1:8000/docs

### Start services manually

```bat
cd traffic-ml
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m uvicorn api:app --host 127.0.0.1 --port 8000
```

In two more terminals, run `npm ci` and `npm start` in `traffic-backend` and in `traffic-frontend`.

## TomTom API key (optional)

1. Create a key at https://developer.tomtom.com.
2. Copy `.env.example` to `.env` in both `traffic-backend` and `traffic-frontend`.
3. Set `TOMTOM_API_KEY` in the first and `REACT_APP_TOMTOM_API_KEY` in the second.
4. Restart the app.

`.env` files are ignored by git. The frontend key is visible in the browser, so restrict it by domain in the TomTom dashboard. The live TomTom mode has not been tested in this copy because no key was available.

## Deploy on Streamlit Community Cloud

`traffic-ml/app.py` is a Streamlit app. It shows the same React interface (prebuilt in `traffic-ml/ui`) and answers its requests in Python, so the Express and FastAPI servers are not needed there.

1. Sign in at https://share.streamlit.io with GitHub and choose **Create app > Deploy a public app from GitHub**.
2. Repository `shamsheya/DS-04SHAMSHEYA`, branch `main`, main file path `traffic-ml/app.py`.
3. Open **Advanced settings** and select **Python 3.11**.
4. Optional, for live traffic: paste `TOMTOM_API_KEY = "your-key"` into **Secrets**. The map needs the key in the browser, so visitors can see it: restrict it by domain in the TomTom dashboard.
5. Click **Deploy**.

If the app already exists with another Python version, delete it and deploy again: the version cannot be changed afterwards.

Run the Streamlit version locally from the repository root:

```bat
traffic-ml\.venv\Scripts\python.exe -m streamlit run traffic-ml/app.py
```

After changing the frontend, rebuild its Streamlit copy with `npm run build:streamlit` in `traffic-frontend`.

`render.yaml` is an untested alternative that hosts the three separate services on Render.

## Troubleshooting

- **Port in use:** ports 3000, 5000 and 8000 must be free. Find the owner with `netstat -ano | findstr :5000`.
- **"Historical data service is not running":** wait for the ML window to finish loading, or check it for errors.
- **"Model failed to load":** run `train_model.py`, then restart the ML service.
- **UnicodeEncodeError in `test.py` or `test_model.py`:** run `set PYTHONUTF8=1` first.
- **"Prediction not available":** choose places inside Bangalore, on a weekday.
- **Repeated 401 errors in the browser console without a key:** the TomTom SDK is asking for its copyright text. They are harmless.
