import { useEffect, useState } from "react";
import { api } from "../api/client";

export default function Deployments({ selectedId }) {
  const [deployments, setDeployments] = useState([]);
  const [active, setActive] = useState(null);
  const [error, setError] = useState("");

  const loadAll = async () => {
    try {
      const list = await api.listDeployments();
      setDeployments(list || []);
      if (selectedId && !active) {
        const found = list.find((d) => d.id === selectedId);
        if (found) setActive(found);
      }
    } catch (err) {
      setError(err.message);
    }
  };

  useEffect(() => { loadAll(); }, [selectedId]);

  useEffect(() => {
    const hasRunning = deployments.some((d) => d.status === "queued" || d.status === "running");
    if (!hasRunning) return;
    const timer = setInterval(async () => {
      try {
        const list = await api.listDeployments();
        setDeployments(list || []);
        if (active) {
          const updated = list.find((d) => d.id === active.id);
          if (updated) setActive(updated);
        }
      } catch (err) {
        setError(err.message);
      }
    }, 3000);
    return () => clearInterval(timer);
  }, [deployments, active]);

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2>Deployments</h2>
          <p className="muted">Live Jenkins pipeline status, image tags, and per-target results</p>
        </div>
        <button className="btn-secondary" onClick={loadAll}>Refresh</button>
      </div>

      {error && <div className="alert error">{error}</div>}

      <div className="card table-wrap">
        <table>
          <thead>
            <tr>
              <th>Project</th>
              <th>Mode</th>
              <th>Target</th>
              <th>Image Tag</th>
              <th>Status</th>
              <th>Created</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {deployments.length === 0 ? (
              <tr><td colSpan="7" className="muted">No deployments yet.</td></tr>
            ) : (
              deployments.map((d) => (
                <tr key={d.id}>
                  <td>{d.project_name}</td>
                  <td>{d.deployment_mode}</td>
                  <td>{d.target}</td>
                  <td><code>{d.image_tag}</code></td>
                  <td><span className={`badge ${d.status}`}>{d.status}</span></td>
                  <td className="small">{new Date(d.created_at).toLocaleString()}</td>
                  <td className="row-actions">
                    <button className="btn-secondary small" onClick={() => setActive(d)}>Details</button>
                    {d.jenkins_build_url && (
                      <a className="btn-secondary small" href={d.jenkins_build_url} target="_blank" rel="noreferrer">
                        Jenkins
                      </a>
                    )}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {active && (
        <div className="card section">
          <div className="card-top">
            <h3>Deployment Detail: {active.project_name} (<code>{active.id}</code>)</h3>
            <button className="btn-secondary small" onClick={() => setActive(null)}>Close</button>
          </div>
          <p><strong>Repository:</strong> {active.repository_url} ({active.branch})</p>
          <p><strong>Status:</strong> <span className={`badge ${active.status}`}>{active.status}</span></p>
          {active.error_message && <div className="alert error">{active.error_message}</div>}
          {active.target_result && (
            <pre className="code-block">{JSON.stringify(active.target_result, null, 2)}</pre>
          )}
        </div>
      )}
    </div>
  );
}