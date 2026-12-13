import { useState } from "react";
import Overview from "./pages/Overview";
import NewDeployment from "./pages/NewDeployment";
import Deployments from "./pages/Deployments";
import SecurityRules from "./pages/SecurityRules";
import Settings from "./pages/Settings";

export default function App() {
  const [tab, setTab] = useState("overview");
  const [selectedDeploymentId, setSelectedDeploymentId] = useState(null);

  const handleCreated = (id) => {
    setSelectedDeploymentId(id);
    setTab("deployments");
  };

  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="brand">
          <span className="dot" />
          <h1>BridgeOps</h1>
        </div>
        <nav>
          <button className={tab === "overview" ? "active" : ""} onClick={() => setTab("overview")}>Overview</button>
          <button className={tab === "new" ? "active" : ""} onClick={() => setTab("new")}>New Deployment</button>
          <button className={tab === "deployments" ? "active" : ""} onClick={() => setTab("deployments")}>Deployments</button>
          <button className={tab === "security" ? "active" : ""} onClick={() => setTab("security")}>Security Rules</button>
          <button className={tab === "settings" ? "active" : ""} onClick={() => setTab("settings")}>Settings</button>
        </nav>
      </aside>

      <main className="content">
        {tab === "overview" && <Overview onNavigate={setTab} />}
        {tab === "new" && <NewDeployment onCreated={handleCreated} />}
        {tab === "deployments" && <Deployments selectedId={selectedDeploymentId} />}
        {tab === "security" && <SecurityRules />}
        {tab === "settings" && <Settings />}
      </main>
    </div>
  );
}