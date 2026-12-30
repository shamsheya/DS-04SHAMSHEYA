import { fetchTrafficFlow } from "../services/tomtomService.js";
import { hasTomTomKey, fetchFallback, sendFallbackError } from "../services/fallbackService.js";

export const getTrafficFlow = async (req, res) => {
  const { lat, lon } = req.query;

  console.log("Received request for lat =", lat, "lon =", lon);

  if (!lat || !lon) {
    return res.status(400).json({ message: "lat and lon are required" });
  }

  if (!hasTomTomKey()) {
    try {
      return res.json(await fetchFallback("flow", { lat, lon }));
    } catch (err) {
      return sendFallbackError(res, err);
    }
  }

  try {
    const data = await fetchTrafficFlow(lat, lon);

    //console.log("TomTom API Response:", data);

    res.json(data);
  } catch (err) {
    console.log("ERROR in controller:", err.response?.data || err.message);
    res.status(500).json({ message: "Error fetching traffic data" });
  }
};
