import { fetchTrafficIncidents } from "../services/tomtomIncidents.js";
import { hasTomTomKey } from "../services/fallbackService.js";

export const getTrafficIncidents = async (req, res) => {
  try {
    const { bbox } = req.query; // minLon,minLat,maxLon,maxLat

    if (!bbox) {
      return res.status(400).json({ message: "bbox is required" });
    }

    if (!hasTomTomKey()) {
      return res.status(503).json({ message: "Live incidents need a TomTom API key; the dataset has no incident data." });
    }

    const data = await fetchTrafficIncidents(bbox);
    res.json(data);

  } catch (err) {
    console.error("Incident Controller Error:", err.message);
    res.status(500).json({ message: "Error fetching incidents" });
  }
};
