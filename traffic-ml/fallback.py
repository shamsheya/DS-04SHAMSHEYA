"""Historical fallback used when no TomTom API key is configured.

Everything here is derived from the project's own dataset (hourly weekday
travel times between Bangalore wards). Nothing is live traffic, and routes are
ward-to-ward paths, not road geometry.
"""
import heapq
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
from fastapi import APIRouter, HTTPException
from shapely import STRtree
from shapely.geometry import Point, shape

BASE = Path(__file__).resolve().parent
IST = timezone(timedelta(hours=5, minutes=30))
CONGESTED_RATIO = 1.25  # a leg is "congested" when 25% slower than its best hour

router = APIRouter(prefix="/fallback")


def haversine(a, b):
    lat1, lon1, lat2, lon2 = map(np.radians, (*a, *b))
    h = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return float(2 * 6371 * np.arcsin(np.sqrt(h)))


def load_times():
    """times[src, dst, hour] in seconds, NaN where there is no observation.

    The CSV is converted once to a small .npy file, so a running server does
    not need the memory to parse it (this matters on small cloud instances).
    """
    cache = BASE / "ward_times.npy"
    if not cache.exists():
        import pandas as pd

        df = pd.read_csv(
            BASE / "bangalore-wards-2019-3-OnlyWeekdays-HourlyAggregate.csv",
            usecols=["sourceid", "dstid", "hod", "mean_travel_time"],
        )
        size = int(max(df.sourceid.max(), df.dstid.max())) + 1
        times = np.full((size, size, 24), np.nan, dtype=np.float32)
        times[df.sourceid, df.dstid, df.hod] = df.mean_travel_time
        np.save(cache, times)
    return np.load(cache)


class WardNetwork:
    def __init__(self):
        with open(BASE / "bangalore_wards.json", encoding="utf-8") as f:
            features = json.load(f)["features"]
        self.ids = [int(w["properties"]["MOVEMENT_ID"]) for w in features]
        shapes = [shape(w["geometry"]) for w in features]
        self.names = {i: w["properties"]["WARD_NAME"] for i, w in zip(self.ids, features)}
        self.pos = {i: (g.centroid.y, g.centroid.x) for i, g in zip(self.ids, shapes)}
        self.tree = STRtree(shapes)
        self.times = load_times()

        # Graph edges join wards whose boundaries touch (~50 m tolerance).
        self.neighbours = {i: [] for i in self.pos}
        left, right = self.tree.query(shapes, predicate="dwithin", distance=0.0005)
        for a, b in ((self.ids[x], self.ids[y]) for x, y in zip(left, right)):
            if a != b:
                self.neighbours[a].append(b)

        # Fastest observed edge speed keeps the A* heuristic admissible.
        self.max_speed = max(
            haversine(self.pos[a], self.pos[b]) / self.best(a, b)
            for a, nbs in self.neighbours.items() for b in nbs
            if not np.isnan(self.times[a, b]).all()
        )

    def best(self, a, b):
        return float(np.nanmin(self.times[a, b]))

    def ward_at(self, lat, lon):
        hits = self.tree.query(Point(lon, lat), predicate="covered_by")
        if len(hits) == 0:
            raise HTTPException(404, "Historical data only covers Bangalore. Add a TomTom API key for other places.")
        return self.ids[hits[0]]

    def shortest_path(self, src, dst, hod, algorithm):
        """Dijkstra, or A* when a travel-time lower bound is added to the priority."""
        def h(node):
            return haversine(self.pos[node], self.pos[dst]) / self.max_speed if algorithm == "astar" else 0.0

        cost, prev, done = {src: 0.0}, {}, set()
        queue = [(h(src), src)]
        while queue:
            _, node = heapq.heappop(queue)
            if node in done:
                continue
            done.add(node)
            if node == dst:
                path = [node]
                while path[-1] != src:
                    path.append(prev[path[-1]])
                return path[::-1], cost[dst], len(done)
            for nb in self.neighbours[node]:
                t = float(self.times[node, nb, hod])
                if np.isnan(t):
                    continue
                if cost[node] + t < cost.get(nb, np.inf):
                    cost[nb], prev[nb] = cost[node] + t, node
                    heapq.heappush(queue, (cost[nb] + h(nb), nb))
        raise HTTPException(404, "No historical path between these places at this hour.")


net = WardNetwork()


def resolve_hour(hod):
    if hod is None:
        return datetime.now(IST).hour
    if not 0 <= hod <= 23:
        raise HTTPException(422, "hod must be between 0 and 23")
    return hod


@router.get("/search")
def search(query: str):
    q = query.strip().lower()
    hits = sorted((i for i, n in net.names.items() if q in n.lower()),
                  key=lambda i: (not net.names[i].lower().startswith(q), net.names[i]))
    return {"source": "historical", "results": [
        {"id": f"ward-{i}",
         "address": {"streetName": net.names[i], "freeformAddress": f"{net.names[i]}, Bengaluru"},
         "position": {"lat": net.pos[i][0], "lon": net.pos[i][1]}}
        for i in hits[:5]]}


@router.get("/flow")
def flow(lat: float, lon: float, hod: int | None = None):
    hod = resolve_hour(hod)
    ward = net.ward_at(lat, lon)
    now, free = [], []
    for nb in net.neighbours[ward]:
        for a, b in ((ward, nb), (nb, ward)):
            t = net.times[a, b, hod]
            if not np.isnan(t):
                km = haversine(net.pos[a], net.pos[b])
                now.append(km / t * 3600)
                free.append(km / net.best(a, b) * 3600)
    if not now:
        raise HTTPException(404, "No historical observations for this ward at this hour.")
    return {"source": "historical", "ward": net.names[ward], "hod": hod, "flowSegmentData": {
        "currentSpeed": round(float(np.median(now)), 1),
        "freeFlowSpeed": round(float(np.median(free)), 1),
        "roadClosure": None}}


@router.get("/route")
def route(startLat: float, startLon: float, endLat: float, endLon: float,
          hod: int | None = None, algorithm: str = "dijkstra"):
    if algorithm not in ("dijkstra", "astar"):
        raise HTTPException(422, "algorithm must be dijkstra or astar")
    hod = resolve_hour(hod)
    src, dst = net.ward_at(startLat, startLon), net.ward_at(endLat, endLon)
    if src == dst:
        raise HTTPException(422, "Start and destination are in the same ward; the dataset cannot route within a ward.")
    path, path_seconds, explored = net.shortest_path(src, dst, hod, algorithm)

    # The directly observed ward-pair time is a better ETA than the sum of hops,
    # because every hop's average includes its own local start/stop overhead.
    direct = float(net.times[src, dst, hod])
    if np.isnan(direct):
        seconds, ideal, basis = path_seconds, sum(net.best(a, b) for a, b in zip(path, path[1:])), "sum-of-hops"
    else:
        seconds, ideal, basis = direct, net.best(src, dst), "observed-ward-pair"

    points = [(startLat, startLon), *(net.pos[w] for w in path[1:-1]), (endLat, endLon)]
    legs = [haversine(a, b) for a, b in zip(points, points[1:])]
    congested = sum(km for km, a, b in zip(legs, path, path[1:])
                    if net.times[a, b, hod] > CONGESTED_RATIO * net.best(a, b))
    return {
        "source": "historical", "algorithm": algorithm, "hod": hod, "etaBasis": basis,
        "wards": [net.names[w] for w in path], "pathCostSeconds": round(path_seconds, 1), "nodesExplored": explored,
        "points": [{"latitude": a, "longitude": b} for a, b in points],
        "summary": {
            "lengthInMeters": round(sum(legs) * 1000),
            "travelTimeInSeconds": round(seconds),
            "noTrafficTravelTimeInSeconds": round(ideal),
            "trafficDelayInSeconds": round(seconds - ideal),
            "trafficLengthInMeters": round(congested * 1000)}}
