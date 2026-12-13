import { useEffect, useState } from "react";
import { api } from "../api/client";

const EMPTY_FORM = {
  target: "aws_ec2",
  name: "",
  protocol: "tcp",
  port: 8000,
  source_cidr: "0.0.0.0/0",
  description: "",
  enabled: true,
};

export default function SecurityRules() {
  const [rules, setRules] = useState([]);
  const [form, setForm] = useState(EMPTY_FORM);
  const [editingId, setEditingId] = useState(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const loadRules = async () => {
    try {
      const data = await api.listRules();
      setRules(data || []);
    } catch (err) {
      setError(err.message);
    }
  };

  useEffect(() => { loadRules(); }, []);

  const handleSave = async (e) => {
    e.preventDefault();
    setError("");
    setNotice("");
    try {
      const payload = { ...form, port: Number(form.port) };
      if (editingId) {
        await api.updateRule(editingId, payload);
        setNotice("Rule updated in BridgeOps. Click Apply to update live infrastructure.");
      } else {
        await api.createRule(payload);
        setNotice("Rule saved in BridgeOps. Click Apply to push it to AWS Security Group / UFW.");
      }
      setForm(EMPTY_FORM);
      setEditingId(null);
      loadRules();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleApply = async (rule) => {
    if (rule.source_cidr === "0.0.0.0/0" || rule.source_cidr === "::/0") {
      const confirmed = window.confirm(
        `This rule opens ${rule.protocol.toUpperCase()} port ${rule.port} to the public internet (${rule.source_cidr}). Apply to ${rule.target}?`
      );
      if (!confirmed) return;
    }
    setError("");
    setNotice("");
    try {
      const updated = await api.applyRule(rule.id);
      if (updated.applied) {
        setNotice(`Applied: ${updated.last_apply_message}`);
      } else {
        setError(`Apply failed: ${updated.last_apply_message}`);
      }
      loadRules();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleDelete = async (id) => {
    setError("");
    try {
      await api.deleteRule(id);
      loadRules();
    } catch (err) {
      setError(err.message);
    }
  };

  const startEdit = (r) => {
    setEditingId(r.id);
    setForm({
      target: r.target,
      name: r.name,
      protocol: r.protocol,
      port: r.port,
      source_cidr: r.source_cidr,
      description: r.description || "",
      enabled: r.enabled,
    });
  };

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2>Security & Firewall Rules</h2>
          <p className="muted">Manage AWS Security Group & Ubuntu UFW ingress rules (public SSH port 22 is blocked)</p>
        </div>
      </div>

      {error && <div className="alert error">{error}</div>}
      {notice && <div className="alert ok">{notice}</div>}

      <form className="card form-grid" onSubmit={handleSave}>
        <h3>{editingId ? "Edit Firewall Rule" : "Add Firewall Rule"}</h3>
        <div className="grid-3">
          <label>
            <span>Target</span>
            <select value={form.target} onChange={(e) => setForm({ ...form, target: e.target.value })}>
              <option value="aws_ec2">AWS EC2 Security Group</option>
              <option value="virtualbox">VirtualBox Ubuntu UFW</option>
            </select>
          </label>
          <label>
            <span>Rule Name</span>
            <input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="Allow App HTTP" required />
          </label>
          <label>
            <span>Protocol</span>
            <select value={form.protocol} onChange={(e) => setForm({ ...form, protocol: e.target.value })}>
              <option value="tcp">TCP</option>
              <option value="udp">UDP</option>
            </select>
          </label>
        </div>

        <div className="grid-3">
          <label>
            <span>Port (1–65535)</span>
            <input type="number" min="1" max="65535" value={form.port} onChange={(e) => setForm({ ...form, port: e.target.value })} required />
          </label>
          <label>
            <span>Source CIDR</span>
            <input value={form.source_cidr} onChange={(e) => setForm({ ...form, source_cidr: e.target.value })} placeholder="203.0.113.10/32" required />
          </label>
          <label>
            <span>Description</span>
            <input value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} placeholder="Sample app ingress" />
          </label>
        </div>

        <div className="row-actions">
          <button className="btn-primary" type="submit">{editingId ? "Update Saved Rule" : "Save Rule"}</button>
          {editingId && (
            <button type="button" className="btn-secondary" onClick={() => { setEditingId(null); setForm(EMPTY_FORM); }}>
              Cancel
            </button>
          )}
        </div>
      </form>

      <div className="card table-wrap section">
        <table>
          <thead>
            <tr>
              <th>Target</th>
              <th>Name</th>
              <th>Rule</th>
              <th>Infrastructure State</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {rules.length === 0 ? (
              <tr><td colSpan="5" className="muted">No rules saved yet.</td></tr>
            ) : (
              rules.map((r) => (
                <tr key={r.id}>
                  <td>{r.target}</td>
                  <td>{r.name}</td>
                  <td><code>{r.protocol.toUpperCase()} {r.port} ← {r.source_cidr}</code></td>
                  <td>
                    <span className={`badge ${r.applied ? "success" : "queued"}`}>
                      {r.applied ? "Applied" : "Saved Only"}
                    </span>
                    {r.last_apply_message && <div className="small muted">{r.last_apply_message}</div>}
                  </td>
                  <td className="row-actions">
                    <button className="btn-primary small" onClick={() => handleApply(r)}>Apply</button>
                    <button className="btn-secondary small" onClick={() => startEdit(r)}>Edit</button>
                    <button className="btn-danger small" onClick={() => handleDelete(r.id)}>Delete</button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}