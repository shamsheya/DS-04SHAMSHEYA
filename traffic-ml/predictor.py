"""Random Forest travel-time model, shared by the FastAPI and Streamlit apps."""
import subprocess
import sys
import warnings
from pathlib import Path

import joblib
import numpy as np
from sklearn.exceptions import InconsistentVersionWarning

BASE = Path(__file__).resolve().parent
# The .pkl is a local, uncompressed copy; the .xz is the same model kept in git.
MODEL_FILES = [(BASE / "traffic_model.pkl", "r"), (BASE / "traffic_model.joblib.xz", None)]


def _load_saved():
    for path, mmap_mode in MODEL_FILES:
        if not path.exists():
            continue
        try:
            with warnings.catch_warnings():
                # A model saved by another scikit-learn version is not trustworthy
                warnings.simplefilter("error", InconsistentVersionWarning)
                return joblib.load(path, mmap_mode=mmap_mode)
        except Exception as e:
            print(f"Could not use {path.name}: {type(e).__name__}: {e}")
    return None


def load_model():
    """Load the trained model, training it from the dataset if none is usable."""
    model = _load_saved()
    if model is None:
        print("No usable saved model; training from the dataset...")
        subprocess.run([sys.executable, str(BASE / "train_model.py")], check=True)
        model = _load_saved()
    if model is None:
        raise RuntimeError("Training finished but the model could not be loaded.")
    return model


def haversine(lat1, lon1, lat2, lon2):
    """Calculates the straight-line distance between two coordinates."""
    R = 6371  # Earth radius in km
    phi1, phi2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlambda = np.radians(lon2 - lon1)

    a = np.sin(dphi / 2) ** 2 + np.cos(phi1) * np.cos(phi2) * np.sin(dlambda / 2) ** 2
    c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1 - a))
    return R * c


def predict_travel_time(model, src_lat, src_lon, dest_lat, dest_lon, hod):
    distance_km = haversine(src_lat, src_lon, dest_lat, dest_lon)
    # Order: ['src_lat', 'src_lon', 'dest_lat', 'dest_lon', 'distance_km', 'hod']
    features = [[src_lat, src_lon, dest_lat, dest_lon, distance_km, hod]]
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="X does not have valid feature names")
        seconds = model.predict(features)[0]
    return {
        "predicted_travel_time_seconds": round(float(seconds), 2),
        "distance_km": round(float(distance_km), 2),
        "status": "success",
    }
