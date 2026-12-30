import tt from "@tomtom-international/web-sdk-maps";

export const hasTomTomKey = Boolean(process.env.REACT_APP_TOMTOM_API_KEY);

// Original view (New Delhi) with TomTom; without a key, Bangalore, which is
// the only area the historical dataset covers.
export const DEFAULT_CENTER = hasTomTomKey ? [77.23, 28.61] : [77.5946, 12.9716];

const OSM_STYLE = {
  version: 8,
  sources: {
    osm: {
      type: "raster",
      tiles: ["https://tile.openstreetmap.org/{z}/{x}/{y}.png"],
      tileSize: 256,
      maxzoom: 19,
      attribution: "© OpenStreetMap contributors",
    },
  },
  layers: [{ id: "osm", type: "raster", source: "osm" }],
};

export function createMap(container) {
  const options = { container, center: DEFAULT_CENTER, zoom: 12 };
  return hasTomTomKey
    ? tt.map({ ...options, key: process.env.REACT_APP_TOMTOM_API_KEY })
    : tt.map({ ...options, key: "none", style: OSM_STYLE });
}
