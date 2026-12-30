import axios from "axios";
import { inStreamlit, callPython, getTomTomKey } from "./streamlitBridge";

const API_BASE = process.env.REACT_APP_API_BASE || "http://localhost:5000/api";

const SEARCH_URL = "https://api.tomtom.com/search/2/search";

export const autocompleteSearch = async (query) => {
  if (inStreamlit) return (await callPython("search", { query })).results || [];

  const key = getTomTomKey();

  // No key: search the dataset's Bangalore wards instead of TomTom places
  if (!key) {
    const { data } = await axios.get(`${API_BASE}/traffic/search`, { params: { query } });
    return data.results || [];
  }

  const url = `${SEARCH_URL}/${encodeURIComponent(query)}.json?key=${key}&typeahead=true&limit=5`;

  const { data } = await axios.get(url);
  return data.results || [];
};
