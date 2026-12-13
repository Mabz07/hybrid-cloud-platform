import { useEffect, useState } from "react";
import { api } from "../api/client";

export default function Settings() {
  const [config, setConfig] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api.getConfig().then(setConfig).catch((err) => setError(err.message));
  }, []);

  const rows = config
    ? [
        ["Environment", config.app_env],
        ["Jenkins CI/CD", config.jenkins_configured ? Configured () : "Missing credentials"],
        ["AWS Region", config.aws_region],
        ["AWS EC2 Target", config.aws_ec2_configured ? "Configured" : "Not configured"],
        ["AWS Security Group", config.aws_security_group_configured ? "Configured" : "Not configured"],
        ["AWS Lambda Function", config.aws_lambda_configured ? "Configured" : "Not configured"],
        ["VirtualBox Private VM", config.virtualbox_configured ? Configured () : "Not configured"],
      ]
    : [];

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2>Infrastructure & Settings</h2>
          <p className="muted">Integration readiness flags (secrets and private keys are never exposed to the UI)</p>
        </div>
      </div>

      {error && <div className="alert error">{error}</div>}

      <div className="card table-wrap">
        <table>
          <thead>
            <tr>
              <th>Component</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {rows.map(([label, val]) => (
              <tr key={label}>
                <td><strong>{label}</strong></td>
                <td>{val}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}