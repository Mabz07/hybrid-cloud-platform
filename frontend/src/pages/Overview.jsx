import { useEffect, useState } from "react";
import { api } from "../api/client";

export default function Overview({ onNavigate }) {
  const [health, setHealth] = useState(null);
  const [targets, setTargets] = useState([]);
  const [deployments, setDeployments] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    setError("");
    try {
      const [h, t, d] = await Promise.all([
        api.getHealth(),
        api.getTargets(),
        api.listDeployments(),
      ]);
      setHealth(h);
      setTargets(t.targets || []);
      setDeployments(d || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const counts = deployments.reduce(
    (acc, item) => {
      acc.total += 1;
      acc[item.status] = (acc[item.status] || 0) + 1;
      return acc;
    },
    { total: 0, success: 0, running: 0, failed: 0, queued: 0 }
  );

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2>Platform Overview</h2>
          <p className="muted">Hybrid cloud control plane status and recent pipeline executions</p>
        </div>
        <div className="row-actions">
          <button className="btn-secondary" onClick={load} disabled={loading}>Refresh</button>
          <button className="btn-primary" onClick={() => onNavigate("new")}>+ New Deployment</button>
        </div>
      </div>

      {error && <div className="alert error">Backend unreachable: {error}</div>}

      <div className="grid-4">
        <div className="card stat">
          <span className="muted">API & DB</span>
          <strong>{health?.status === "ok" ? "Online" : "Offline"}</strong>
        </div>
        <div className="card stat">
          <span className="muted">Total Deployments</span>
          <strong>{counts.total}</strong>
        </div>
        <div className="card stat">
          <span className="muted">Succeeded</span>
          <strong className="text-ok">{counts.success}</strong>
        </div>
        <div className="card stat">
          <span className="muted">Failed</span>
          <strong className="text-err">{counts.failed}</strong>
        </div>
      </div>

      <section className="section">
        <h3>Configured Targets</h3>
        <div className="grid-3">
          {targets.map((t) => (
            <div key={t.target} className="card">
              <div className="card-top">
                <strong>{t.name}</strong>
                <span className={`badge ${t.status}`}>{t.status}</span>
              </div>
              <p className="muted small">{t.detail}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="section">
        <h3>Recent Deployments</h3>
        {deployments.length === 0 ? (
          <div className="card muted">No deployments recorded yet.</div>
        ) : (
          <div className="card table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Project</th>
                  <th>Mode</th>
                  <th>Target</th>
                  <th>Image Tag</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {deployments.slice(0, 5).map((d) => (
                  <tr key={d.id}>
                    <td>{d.project_name}</td>
                    <td>{d.deployment_mode}</td>
                    <td>{d.target}</td>
                    <td><code>{d.image_tag}</code></td>
                    <td><span className={`badge ${d.status}`}>{d.status}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}