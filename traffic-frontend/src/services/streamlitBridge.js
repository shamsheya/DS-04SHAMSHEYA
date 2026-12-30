// When the app is embedded in Streamlit there is no HTTP backend: requests go to
// the Python script through Streamlit's component protocol instead.
export const inStreamlit = process.env.REACT_APP_STREAMLIT === "true";

let runtimeKey = "";
export const getTomTomKey = () => runtimeKey || process.env.REACT_APP_TOMTOM_API_KEY || "";

const session = Math.random().toString(36).slice(2);
const pending = new Map();
let counter = 0;

const post = (type, payload) =>
  window.parent.postMessage({ isStreamlitMessage: true, type, ...payload }, "*");

export function callPython(kind, params) {
  return new Promise((resolve, reject) => {
    const id = `${session}-${++counter}`;
    pending.set(id, { request: { id, kind, params }, resolve, reject });
    post("streamlit:setComponentValue", {
      dataType: "json",
      value: { pending: [...pending.values()].map((p) => p.request) },
    });
  });
}

// Resolves once Streamlit has sent the first render, which carries the map key.
export function connectStreamlit(frameHeight) {
  return new Promise((ready) => {
    window.addEventListener("message", ({ source, data }) => {
      if (source !== window.parent || data?.type !== "streamlit:render") return;
      runtimeKey = data.args.tomtomKey || "";
      Object.entries(data.args.responses || {}).forEach(([id, r]) => {
        const call = pending.get(id);
        if (!call) return;
        pending.delete(id);
        if (r.ok) return call.resolve(r.data);
        // Same shape as an axios error, so callers handle both alike
        const error = new Error(r.message);
        error.response = { status: r.status, data: { message: r.message } };
        call.reject(error);
      });
      ready();
    });
    post("streamlit:componentReady", { apiVersion: 1 });
    post("streamlit:setFrameHeight", { height: frameHeight });
  });
}
