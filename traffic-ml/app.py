"""Streamlit entry point.

Shows the project's React interface (built into ./ui) as a Streamlit component
and answers its requests in Python. Streamlit Community Cloud runs one Python
process, so this replaces the Express and FastAPI servers used locally.
"""
import os
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
from fastapi import HTTPException

st.set_page_config(page_title="Traffic Congestion Prediction", page_icon="🚦", layout="wide")
st.markdown(
    "<style>.block-container{padding:0;max-width:100%}"
    "header[data-testid=stHeader]{background:none}</style>",
    unsafe_allow_html=True,
)

traffic_ui = components.declare_component("traffic_ui", path=str(Path(__file__).resolve().parent / "ui"))


@st.cache_resource(show_spinner="Loading the traffic model and dataset...")
def load_services():
    import fallback
    from predictor import load_model

    return fallback, load_model()


def tomtom_key():
    try:
        key = st.secrets.get("TOMTOM_API_KEY", "")
    except FileNotFoundError:  # no secrets configured
        key = ""
    return (key or os.environ.get("TOMTOM_API_KEY", "")).strip()


def answer(kind, p, key, history, model):
    """Serve one request from the interface; the same routes the backends offer."""
    import tomtom
    from predictor import predict_travel_time

    if kind == "predict":
        coords = [float(p[k]) for k in ("src_lat", "src_lon", "dest_lat", "dest_lon")]
        return predict_travel_time(model, *coords, int(p["hod"]))
    if kind == "search":
        query = str(p["query"])[:100]
        return tomtom.search(key, query) if key else history.search(query)
    if kind == "flow":
        lat, lon = float(p["lat"]), float(p["lon"])
        return tomtom.flow(key, lat, lon) if key else history.flow(lat, lon)
    if kind == "route":
        coords = [float(p[k]) for k in ("startLat", "startLon", "endLat", "endLon")]
        return tomtom.route(key, *coords) if key else history.route(*coords)
    if kind == "incidents":
        if not key:
            raise HTTPException(503, "Live incidents need a TomTom API key; the dataset has no incident data.")
        west, south, east, north = map(float, str(p["bbox"]).split(","))
        return tomtom.incidents(key, f"{west},{south},{east},{north}")
    raise HTTPException(400, "Unknown request")


def respond(request, key, history, model):
    from tomtom import TomTomError

    try:
        return {"ok": True, "data": answer(request["kind"], request["params"], key, history, model)}
    except HTTPException as e:
        return {"ok": False, "status": e.status_code, "message": e.detail}
    except TomTomError as e:
        return {"ok": False, "status": 502, "message": str(e)}
    except (KeyError, TypeError, ValueError):
        return {"ok": False, "status": 400, "message": "Invalid request"}


history, model = load_services()
key = tomtom_key()
responses = st.session_state.setdefault("responses", {})

value = traffic_ui(responses=responses, tomtomKey=key, key="traffic-ui", default={"pending": []})

# The interface sends every unanswered request each time, so none is lost when
# several are made at once.
pending = value["pending"]
if any(r["id"] not in responses for r in pending):
    st.session_state["responses"] = {
        r["id"]: responses.get(r["id"]) or respond(r, key, history, model) for r in pending
    }
    st.rerun()
