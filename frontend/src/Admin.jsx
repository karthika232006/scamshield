import { useState } from "react";

const API = "http://127.0.0.1:8000";
const KNOWN = [
  "Fake KYC / Bank",
  "UPI Refund",
  "Fake Job Offer",
  "Fake Parcel / Courier",
  "Lottery / Prize",
  "Electricity Bill",
  "Loan App Harassment",
  "Investment / Crypto",
];

export default function Admin({ onBack }) {
  const [password, setPassword] = useState("");
  const [reports, setReports] = useState(null);
  const [types, setTypes] = useState({});
  const [msg, setMsg] = useState("");

  async function api(path, options = {}) {
    const res = await fetch(API + path, {
      ...options,
      headers: { "Content-Type": "application/json", "X-Admin-Password": password },
    });
    if (!res.ok) {
      let detail = "Error " + res.status;
      try {
        detail = (await res.json()).detail || detail;
      } catch {}
      throw new Error(detail);
    }
    return res.json();
  }

  async function load() {
    setMsg("");
    try {
      const data = await api("/admin/reports?status=pending");
      setReports(data);
      const t = {};
      data.forEach((r) => {
        t[r.id] = r.scam_type && r.scam_type !== "None" ? r.scam_type : "";
      });
      setTypes(t);
    } catch (e) {
      setReports(null);
      setMsg(e.message);
    }
  }

  async function approve(r) {
    setMsg("");
    try {
      await api("/admin/reports/" + r.id + "/approve", {
        method: "POST",
        body: JSON.stringify({ scam_type: types[r.id] || "" }),
      });
      setMsg("✅ Added to the scam database.");
      load();
    } catch (e) {
      setMsg(e.message);
    }
  }

  async function reject(r) {
    setMsg("");
    try {
      await api("/admin/reports/" + r.id + "/reject", { method: "POST" });
      load();
    } catch (e) {
      setMsg(e.message);
    }
  }

  return (
    <>
      <header className="hero">
        <div className="hero-inner">
          <h1>🔐 ScamShield Admin</h1>
          <p>Review reported messages and add the real scams to the database.</p>
        </div>
      </header>

      <main className="container">
        <div className="card">
          <div className="actions" style={{ marginTop: 0 }}>
            <input
              className="text-input"
              type="password"
              placeholder="Admin password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && load()}
            />
            <button className="btn" onClick={load}>Load reports</button>
            <button className="btn btn-ghost" onClick={onBack}>← Back to app</button>
          </div>
          {msg && <div className="hint">{msg}</div>}
        </div>

        {reports && reports.length === 0 && (
          <div className="card" style={{ marginTop: 20 }}>No pending reports. 🎉</div>
        )}

        {reports &&
          reports.map((r) => (
            <div key={r.id} className="card report-item">
              <div className="upload-meta">
                Report #{r.id} · {new Date(r.created_at).toLocaleString()}
              </div>
              <div className="report-msg">{r.message}</div>
              <div className="actions">
                <input
                  className="text-input"
                  list="scam-types"
                  placeholder="Scam type"
                  value={types[r.id] || ""}
                  onChange={(e) => setTypes({ ...types, [r.id]: e.target.value })}
                />
                <button className="btn" onClick={() => approve(r)}>Approve</button>
                <button className="btn btn-ghost" onClick={() => reject(r)}>Reject</button>
              </div>
            </div>
          ))}

        <datalist id="scam-types">
          {KNOWN.map((k) => (
            <option key={k} value={k} />
          ))}
        </datalist>
      </main>
    </>
  );
}