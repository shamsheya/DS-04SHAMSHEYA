import { BrowserRouter, MemoryRouter, Routes, Route } from "react-router-dom";
import Navbar from "./components/Navbar";

import TrafficOverview from "./pages/TrafficOverview";
import MapRouting from "./pages/MapRouting";
import { inStreamlit } from "./services/streamlitBridge";

// Inside Streamlit the page URL belongs to Streamlit, not to this app
const Router = inStreamlit ? MemoryRouter : BrowserRouter;

function App() {
  return (
    <Router>
      <Navbar />

      <div style={{ padding: "20px" }}>
        <Routes>
          <Route path="/" element={<TrafficOverview />} />
          <Route path="/traffic" element={<TrafficOverview />} />
          <Route path="/route" element={<MapRouting />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;
