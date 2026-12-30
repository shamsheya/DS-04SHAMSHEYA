import dotenv from "dotenv";
dotenv.config({ path: new URL("../.env", import.meta.url) });


import express from "express";
import cors from "cors";
import trafficRoutes from "./routes/trafficRoutes.js";
import { hasTomTomKey } from "./services/fallbackService.js";

const app = express();
app.use(cors());

app.use("/api/traffic", trafficRoutes);

app.get("/api/health", (req, res) =>
  res.json({ status: "ok", trafficSource: hasTomTomKey() ? "tomtom" : "historical" })
);

const PORT = process.env.PORT || 5000;
app.listen(PORT, () => console.log(`Backend running on port ${PORT}`));
