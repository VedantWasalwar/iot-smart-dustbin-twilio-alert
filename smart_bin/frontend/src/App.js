import React, { useEffect, useMemo, useRef, useState } from "react";

// CRA reads `REACT_APP_*` env vars at build time.
// Set REACT_APP_SERVER_IP to your laptop/server IP on the SAME WiFi.
const API_BASE = process.env.REACT_APP_SERVER_IP
  ? `http://${process.env.REACT_APP_SERVER_IP}:8000`
  : "http://localhost:8000";
const STATUS_URL = `${API_BASE}/api/status/`;

function formatDate(value) {
  if (!value) return "—";
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return String(value);
  return d.toLocaleString();
}

function playAlertBeep() {
  try {
    const AudioContext = window.AudioContext || window.webkitAudioContext;
    if (!AudioContext) return;
    const ctx = new AudioContext();
    const o = ctx.createOscillator();
    const g = ctx.createGain();
    o.type = "sine";
    o.frequency.value = 880;
    g.gain.value = 0.05;
    o.connect(g);
    g.connect(ctx.destination);
    o.start();
    setTimeout(() => {
      o.stop();
      ctx.close();
    }, 350);
  } catch {
    
  }
}

export default function App() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const lastStatusRef = useRef(null);
  const inFlightRef = useRef(false);

  const status = data?.status ?? null;
  const isFull = status === "FULL";
  const statusLabel = status ?? "—";

  const cardClassName = useMemo(() => {
    if (isFull) return "card card-full blink";
    if (status === "EMPTY") return "card card-empty";
    return "card";
  }, [isFull, status]);

  async function fetchStatus() {
    if (inFlightRef.current) return;
    inFlightRef.current = true;

    try {
      setLoading(true);
      setError("");
      const res = await fetch(STATUS_URL, { cache: "no-store" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const json = await res.json();
      setData(json);

      const prev = lastStatusRef.current;
      const next = json?.status ?? null;
      // Play sound only when status changes to FULL
      if (next === "FULL" && prev !== "FULL") {
        playAlertBeep();
      }
      lastStatusRef.current = next;
    } catch (e) {
      setError(e?.message || "Failed to fetch status");
    } finally {
      setLoading(false);
      inFlightRef.current = false;
    }
  }

  useEffect(() => {
    fetchStatus();
    const id = setInterval(fetchStatus, 5000);
    return () => clearInterval(id);
    
  }, []);

  return (
    <div className="page">
      <div className="container">
        <h1 className="title">Smart Waste Bin Dashboard</h1>

        <div className={cardClassName}>
          <div className="headerRow">
            <div className="statusPill" aria-label="status">
              <span
                className={isFull ? "statusIcon blinkIcon" : "statusIcon"}
                aria-hidden="true"
              >
                {isFull ? "⚠️" : status === "EMPTY" ? "✅" : "⏳"}
              </span>
              <span className="statusText">{statusLabel}</span>
            </div>

            {loading ? (
              <div className="spinner" title="Loading" />
            ) : (
              <button className="refreshBtn" onClick={fetchStatus}>
                Refresh
              </button>
            )}
          </div>

          {error ? <div className="errorBox">Error: {error}</div> : null}

          <div className="metricGrid">
            <div className="metric">
              <div className="metricLabel">Distance (cm)</div>
              <div className="metricValue">
                {data?.distance == null ? "—" : Number(data.distance).toFixed(1)}
              </div>
            </div>

            <div className="metric">
              <div className="metricLabel">Last Updated</div>
              <div className="metricValueSmall">{formatDate(data?.timestamp)}</div>
            </div>

            <div className="metric">
              <div className="metricLabel">Last Alert Sent</div>
              <div className="metricValueSmall">{formatDate(data?.last_alert_sent)}</div>
            </div>
          </div>

          <div className="hint">
            Auto-refreshes every 5 seconds from <code>{STATUS_URL}</code>
          </div>
        </div>
      </div>
    </div>
  );
}

