// Builds the interface into traffic-ml/ui for the Streamlit app.
const { spawnSync } = require("child_process");
const path = require("path");

const { status } = spawnSync(
  process.execPath,
  [require.resolve("react-scripts/bin/react-scripts.js"), "build"],
  {
    stdio: "inherit",
    env: {
      ...process.env,
      REACT_APP_STREAMLIT: "true",
      REACT_APP_TOMTOM_API_KEY: "", // never bake a local key into committed files
      PUBLIC_URL: ".",
      GENERATE_SOURCEMAP: "false",
      BUILD_PATH: path.resolve(__dirname, "../../traffic-ml/ui"),
    },
  }
);
process.exit(status ?? 1);
