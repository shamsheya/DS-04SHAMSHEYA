import axios from "axios";

// Used only when TOMTOM_API_KEY is not set: historical estimates computed by
// the Python service from the project's dataset. Never live data.
const ML_URL = process.env.ML_API_URL || "http://127.0.0.1:8000";

export const hasTomTomKey = () => Boolean(process.env.TOMTOM_API_KEY?.trim());

export async function fetchFallback(kind, params) {
  const { data } = await axios.get(`${ML_URL}/fallback/${kind}`, { params });
  return data;
}

export function sendFallbackError(res, err) {
  const status = err.response?.status || 503;
  const message = err.response?.data?.detail || "Historical data service is not running on port 8000.";
  return res.status(status).json({ message });
}
