import axios from "axios";

// Dev: React runs on :3000 and calls backend on :8000.
// Prod/tunnel: React is served by the backend (same origin), so we call relative URLs.
const getApiBaseUrl = () => {
  if (typeof window !== "undefined") {
    const { hostname, port, origin } = window.location;
    if (port === "3000") {
      const useHost = hostname === "localhost" ? "127.0.0.1" : hostname;
      return `http://${useHost}:8000`;
    }
    return origin;
  }
  return "http://127.0.0.1:8000";
};

const baseURL = getApiBaseUrl();
const API = axios.create({ baseURL });

export default API;
export { baseURL };
