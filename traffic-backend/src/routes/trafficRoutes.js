import express from "express";
import { getTrafficFlow } from "../controllers/trafficController.js";
import { getTrafficIncidents } from "../controllers/incidentController.js";
import { getRoute } from "../controllers/routeController.js";
import { fetchFallback, sendFallbackError } from "../services/fallbackService.js";

const router = express.Router();

// Traffic flow
router.get("/flow", getTrafficFlow);

// Traffic incidents (NEW)
router.get("/incidents", getTrafficIncidents);

router.get("/route", getRoute);

// Place search over dataset wards (the frontend uses this when it has no TomTom key)
router.get("/search", async (req, res) => {
  try {
    res.json(await fetchFallback("search", { query: req.query.query || "" }));
  } catch (err) {
    sendFallbackError(res, err);
  }
});

export default router;
