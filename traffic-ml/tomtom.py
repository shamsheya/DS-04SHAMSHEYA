"""TomTom calls for the Streamlit app (same requests as traffic-backend)."""
import requests

API = "https://api.tomtom.com"


class TomTomError(Exception):
    pass


def _get(path, key, **params):
    try:
        r = requests.get(f"{API}{path}", params={"key": key, **params}, timeout=20)
    except requests.RequestException as e:
        # str(e) contains the URL and therefore the key: never pass it on
        raise TomTomError(f"TomTom could not be reached ({type(e).__name__}).") from None
    if not r.ok:
        raise TomTomError(f"TomTom returned HTTP {r.status_code}. Check the API key and quota.")
    return r.json()


def flow(key, lat, lon):
    return _get("/traffic/services/4/flowSegmentData/relative0/10/json", key, point=f"{lat},{lon}")


def incidents(key, bbox):
    return _get("/traffic/services/5/incidentDetails", key, bbox=bbox)


def search(key, query):
    path = f"/search/2/search/{requests.utils.quote(query, safe='')}.json"
    return _get(path, key, typeahead="true", limit=5)


def route(key, start_lat, start_lon, end_lat, end_lon):
    data = _get(f"/routing/1/calculateRoute/{start_lat},{start_lon}:{end_lat},{end_lon}/json", key,
                traffic="true", routeRepresentation="polyline", computeTravelTimeFor="all")
    if not data.get("routes"):
        raise TomTomError("No route returned from TomTom")
    first = data["routes"][0]
    return {"points": first["legs"][0]["points"], "summary": first["summary"]}
