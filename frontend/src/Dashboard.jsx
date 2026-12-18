import { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  Cell,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";

const PALETTE = ["#4f46e5", "#2563eb", "#0891b2", "#059669", "#d97706", "#dc2626", "#7c3aed", "#db2777"];

export default function Dashboard({ refresh }) {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    fetch("http://127.0.0.1:8000/stats")
      .then((r) => r.json())
      .then(setStats)
      .catch(() => setStats(null));
  }, [refresh]);

  if (!stats || stats.total === 0) return null;

  const count = (name) => (stats.by_risk.find((r) => r.name === name) || { count: 0 }).count;
  const scams = count("High") + count("Medium");
  const safe = count("Low");

  return (
    <section className="card dash">
      <h2>📊 Scam trends</h2>

      <div className="stats">
        <div className="stat"><b>{stats.total}</b><span>Messages checked</span></div>
        <div className="stat"><b>{scams}</b><span>Scams detected</span></div>
        <div className="stat"><b>{safe}</b><span>Looked safe</span></div>
      </div>

      {stats.by_type.length === 0 ? (
        <p style={{ color: "#6b7280" }}>No scams detected yet.</p>
      ) : (
        <div style={{ width: "100%", height: Math.max(200, stats.by_type.length * 48) }}>
          <ResponsiveContainer>
            <BarChart data={stats.by_type} layout="vertical" margin={{ left: 10, right: 16 }}>
              <CartesianGrid strokeDasharray="3 3" horizontal={false} />
              <XAxis type="number" allowDecimals={false} />
              <YAxis type="category" dataKey="name" width={150} tick={{ fontSize: 13 }} />
              <Tooltip />
              <Bar dataKey="count" radius={[0, 6, 6, 0]}>
                {stats.by_type.map((_, i) => (
                  <Cell key={i} fill={PALETTE[i % PALETTE.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </section>
  );
}