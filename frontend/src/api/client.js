import axios from "axios";

const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000/api";

export async function fetchStocks() {
    const resp = await axios.get(`${API_BASE}/stocks`);
    return resp.data;
}
