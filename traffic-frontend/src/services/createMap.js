import tt from "@tomtom-international/web-sdk-maps";
import { getTomTomKey } from "./streamlitBridge";

export const hasTomTomKey = () => Boolean(getTomTomKey());

// Original view (New Delhi) with TomTom; without a key, Bangalore, which is
// the only area the historical dataset covers.
export const defaultCenter = () => (hasTomTomKey() ? [77.23, 28.61] : [77.5946, 12.9716]);

const OSM_STYLE = {
  version: 8,
  sources: {
    osm: {
      type: "raster",
      tiles: ["https://tile.openstreetmap.org/{z}/{x}/{y}.png"],
      tileSize: 256,
      maxzoom: 19,
    },
  },
  layers: [{ id: "osm", type: "raster", source: "osm" }],
};

// The TomTom SDK only shows TomTom's own credit, so add the one OSM requires.
function osmCredit() {
  const link = document.createElement("a");
  link.href = "https://www.openstreetmap.org/copyright";
  link.textContent = "© OpenStreetMap contributors";
  link.className = "mapboxgl-ctrl";
  link.style.cssText = "background:rgba(255,255,255,.8);padding:2px 6px;font-size:11px;color:#333";
  return { onAdd: () => link, onRemove: () => link.remove() };
}

export function createMap(container) {
  const options = { container, center: defaultCenter(), zoom: 12 };
  if (hasTomTomKey()) {
    return tt.map({ ...options, key: getTomTomKey() });
  }
  const map = tt.map({ ...options, key: "none", style: OSM_STYLE });
  map.addControl(osmCredit(), "bottom-left");
  return map;
}
