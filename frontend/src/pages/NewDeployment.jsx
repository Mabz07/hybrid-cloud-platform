import { useState } from "react";
import { api } from "../api/client";

const MODE_TARGETS = {
  public: { target: "aws_ec2", label: "AWS EC2 (Public Cloud)" },
  private: { target: "virtualbox", label: "VirtualBox Ubuntu VM (Private Cloud)" },
  hybrid: { target: "both", label: "Both AWS EC2 + VirtualBox VM" },
  lambda: { target: "aws_lambda", label: "AWS Lambda (Serverless)" },
};

export default function NewDeployment({ onCreated }) {
  const [projectName, setProjectName] = useState("bridgeops-sample");
  const [repositoryUrl, setRepositoryUrl] = useState("https://github.com/Mabz07/hybridcloud-platform.git");
  const [branch, setBranch] = useState("main");
  const [mode, setMode] = useState("public");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const selectedTarget = MODE_TARGETS[mode];

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (submitting) return;
    setSubmitting(true);
    setError("");
    try {
      const created = await api.createDeployment({
        project_name: projectName,
        repository_url: repositoryUrl,
        branch,
        deployment_mode: mode,
        target: selectedTarget.target,
      });
      await api.triggerDeployment(created.id);
      onCreated(created.id);
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2>New Deployment</h2>
          <p className="muted">Configure source repository and target infrastructure for Jenkins execution</p>
        </div>
      </div>

      {error && <div className="alert error">{error}</div>}

      <form className="card form-grid" onSubmit={handleSubmit}>
        <label>
          <span>Project Name</span>
          <input value={projectName} onChange={(e) => setProjectName(e.target.value)} required minLength={2} />
        </label>

        <label>
          <span>Git Repository URL</span>
          <input
            value={repositoryUrl}
            onChange={(e) => setRepositoryUrl(e.target.value)}
            placeholder="https://github.com/Mabz07/hybridcloud-platform.git"
            required
          />
        </label>

        <label>
          <span>Branch</span>
          <input value={branch} onChange={(e) => setBranch(e.target.value)} required />
        </label>

        <label>
          <span>Deployment Mode</span>
          <select value={mode} onChange={(e) => setMode(e.target.value)}>
            <option value="public">Public (AWS EC2)</option>
            <option value="private">Private (VirtualBox VM)</option>
            <option value="hybrid">Hybrid (EC2 + VirtualBox)</option>
            <option value="lambda">Serverless (AWS Lambda)</option>
          </select>
        </label>

        <div className="info-box">
          <strong>Resolved Target:</strong> {selectedTarget.label} (<code>{selectedTarget.target}</code>)
        </div>

        <button className="btn-primary" type="submit" disabled={submitting}>
          {submitting ? "Triggering Jenkins Pipeline..." : "Deploy via Jenkins"}
        </button>
      </form>
    </div>
  );
}