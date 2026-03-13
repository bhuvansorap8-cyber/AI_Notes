#!/usr/bin/env node
/**
 * Start backend and frontend. Waits for backend to be ready before opening frontend.
 */
const { spawn } = require("child_process");
const http = require("http");

const BACKEND_URL = "http://127.0.0.1:8000";
const MAX_WAIT = 15000;

function checkBackend() {
  return new Promise((resolve) => {
    const req = http.get(`${BACKEND_URL}/api/status`, (res) => {
      resolve(res.statusCode === 200);
    });
    req.on("error", () => resolve(false));
    req.setTimeout(2000, () => {
      req.destroy();
      resolve(false);
    });
  });
}

async function waitForBackend() {
  const start = Date.now();
  while (Date.now() - start < MAX_WAIT) {
    if (await checkBackend()) return true;
    await new Promise((r) => setTimeout(r, 500));
  }
  return false;
}

async function main() {
  console.log("Starting backend...");
  const uvicornCmd = process.platform === "win32" ? "python" : "python3";
  const backend = spawn(uvicornCmd, ["-m", "uvicorn", "app.main:app", "--reload", "--host", "0.0.0.0"], {
    stdio: "inherit",
    shell: false,
    cwd: require("path").join(__dirname, ".."),
  });

  backend.on("error", (err) => {
    console.error("\nBackend failed to start:", err.message);
    console.error("\n1. Install Python dependencies: pip install -r requirements.txt");
    console.error("2. Or run backend manually: uvicorn app.main:app --reload --host 0.0.0.0");
    console.error("   Then in another terminal: npm start");
    process.exit(1);
  });

  console.log("Waiting for backend to be ready...");
  const ready = await waitForBackend();
  if (!ready) {
    console.error("\nBackend did not start in time. Check for errors above.");
    backend.kill();
    process.exit(1);
  }
  console.log("Backend is ready at http://localhost:8000\n");

  console.log("Starting frontend...");
  const frontend = spawn("npm", ["start"], {
    stdio: "inherit",
    shell: true,
    cwd: require("path").join(__dirname, ".."),
  });

  frontend.on("error", (err) => {
    console.error("Frontend failed:", err.message);
    backend.kill();
    process.exit(1);
  });

  const shutdown = () => {
    backend.kill();
    frontend.kill();
    process.exit(0);
  };
  process.on("SIGINT", shutdown);
  process.on("SIGTERM", shutdown);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
