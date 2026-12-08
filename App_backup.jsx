
import { useState, useEffect } from "react";
import {
  ShieldCheck, Activity, Server, AlertTriangle,
  CheckCircle, RefreshCw, ShieldAlert, Clock,
  Network, RotateCcw
} from "lucide-react";
import "./App.css";

const initialServices = [
  { id: "login", name: "Student Login", status: "Healthy", detail: "Authentication service" },
  { id: "attendance", name: "Attendance Database", status: "Healthy", detail: "Attendance synchronization" },
  { id: "eligibility", name: "Eligibility Service", status: "Healthy", detail: "Exam eligibility checking" },
  { id: "hall", name: "Hall Ticket Service", status: "Healthy", detail: "Hall ticket generation" }
];

function App() {
  const [services, setServices] = useState(initialServices);
  const [incident, setIncident] = useState(false);
  const [detected, setDetected] = useState(false);
  const [contained, setContained] = useState(false);
  const [recovered, setRecovered] = useState(false);
  const [backendConnected, setBackendConnected] = useState(false);

  const [logs, setLogs] = useState([
    "System started successfully.",
    "All four services are healthy."
  ]);

  const addLog = (message) => {
    setLogs(prev => [
      `${new Date().toLocaleTimeString()} — ${message}`,
      ...prev
    ]);
  };

  // Connect to Flask backend when dashboard loads
  useEffect(() => {
    fetch("http://127.0.0.1:5000/api/dashboard")
      .then(response => {
        if (!response.ok) {
          throw new Error("Backend connection failed");
        }
        return response.json();
      })
      .then(data => {
        const updatedServices = data.services.map(service => ({
          ...service,
          status:
            service.status.charAt(0) +
            service.status.slice(1).toLowerCase(),
          detail:
            initialServices.find(item => item.id === service.id)?.detail || ""
        }));

        setServices(updatedServices);
        setBackendConnected(true);

        addLog("Connected to Flask backend successfully.");
      })
      .catch(error => {
        console.error("Backend error:", error);
        setBackendConnected(false);
        addLog("Backend connection failed. Using local demo data.");
      });
  }, []);

  const simulateFailure = () => {
    setServices(prev => prev.map(s => {
      if (s.id === "attendance") return { ...s, status: "Stale" };
      return s;
    }));

    setIncident(true);
    setDetected(false);
    setContained(false);
    setRecovered(false);

    addLog("Attendance synchronization failure simulated. Data is stale.");
  };

  const detectFailure = () => {
    if (!incident) {
      addLog("No failure detected. All services are healthy.");
      return;
    }

    setDetected(true);
    addLog("Failure detected: Attendance data is stale.");
    addLog("Impact identified: Eligibility and Hall Ticket services.");
  };

  const containFailure = () => {
    if (!detected) return;

    setContained(true);

    setServices(prev => prev.map(s => {
      if (s.id === "eligibility" || s.id === "hall") {
        return { ...s, status: "Blocked" };
      }
      return s;
    }));

    addLog("Affected workflows contained. Student Login remains available.");
  };

  const recoverService = () => {
    if (!contained) {
      addLog("Contain affected workflows before recovery.");
      return;
    }

    setRecovered(true);

    setServices(prev => prev.map(s => {
      if (s.id === "attendance") {
        return { ...s, status: "Healthy" };
      }
      return s;
    }));

    addLog("Attendance synchronization restarted. Fresh data received.");
  };

  const validateRecovery = () => {
    if (!recovered) {
      addLog("Validation failed: Recovery has not completed.");
      return;
    }

    setServices(initialServices);
    setIncident(false);
    setDetected(false);
    setContained(false);
    setRecovered(false);

    addLog("VALIDATION PASSED: Data freshness and service consistency confirmed.");
    addLog("Eligibility and Hall Ticket workflows restored.");
  };

  const resetDemo = () => {
    setServices(initialServices);
    setIncident(false);
    setDetected(false);
    setContained(false);
    setRecovered(false);

    setLogs([
      "Demo reset.",
      "All services are healthy."
    ]);
  };

  const healthyCount = services.filter(
    s => s.status === "Healthy"
  ).length;

  const activeCount = services.filter(
    s => s.status !== "Healthy"
  ).length;

  return (
    <div className="app">

      <aside className="sidebar">
        <div className="brand">
          <ShieldCheck size={30} /> SentryFlow
        </div>

        <p className="side-label">MAIN MENU</p>

        <div className="nav active">
          <Activity size={18} /> Dashboard
        </div>

        <div className="nav">
          <Server size={18} /> Services
        </div>

        <div className="nav">
          <Network size={18} /> Dependencies
        </div>

        <div className="nav">
          <AlertTriangle size={18} /> Incidents
        </div>

        <div className="sidebar-bottom">
          Digital Resilience Platform
          <br />
          Demo Environment
        </div>
      </aside>

      <main className="main">

        <header className="topbar">
          <div>
            <h1>Resilience Dashboard</h1>
            <p>
              Monitor, detect and recover critical digital services.
            </p>
          </div>

          <div className="live">
            <span />
            SYSTEM MONITORING
          </div>
        </header>

        <section className="welcome">
          <div>
            <h2>Welcome to SentryFlow</h2>
            <p>
              Real-time service health and recovery management
            </p>
          </div>
          <ShieldCheck size={52} />
        </section>

        <section className="stats">

          <div className="stat-card">
            <Server />
            <div>
              <h2>04</h2>
              <p>Total Services</p>
            </div>
          </div>

          <div className="stat-card">
            <CheckCircle />
            <div>
              <h2>{healthyCount}</h2>
              <p>Healthy Services</p>
            </div>
          </div>

          <div className="stat-card">
            <AlertTriangle />
            <div>
              <h2>{activeCount}</h2>
              <p>Services Requiring Attention</p>
            </div>
          </div>

          <div className="stat-card">
            <Activity />
            <div>
              <h2>{incident ? "1" : "0"}</h2>
              <p>Active Incidents</p>
            </div>
          </div>

        </section>

        <section className="section">

          <div className="section-heading">
            <div>
              <h2>Service Health</h2>
              <p>Current status of connected services</p>
            </div>

            <span className="count">4 SERVICES</span>
          </div>

          <div className="service-grid">

            {services.map(service => (
              <div className="service-card" key={service.id}>

                <div className="service-icon">
                  <Server />
                </div>

                <h3>{service.name}</h3>
                <p>{service.detail}</p>

                <span className={`status ${service.status.toLowerCase()}`}>
                  ● {service.status.toUpperCase()}
                </span>

              </div>
            ))}

          </div>
        </section>

        <section className="section">

          <div className="section-heading">
            <div>
              <h2>Incident Management</h2>
              <p>Simulate and manage service failures</p>
            </div>

            <span className={incident ? "incident-tag" : "normal-tag"}>
              {incident ? "INCIDENT ACTIVE" : "NO ACTIVE INCIDENT"}
            </span>
          </div>

          <div className="actions">

            <button
              className="danger-btn"
              onClick={simulateFailure}
            >
              <AlertTriangle size={17} />
              Simulate Failure
            </button>

            <button
              className="primary-btn"
              onClick={detectFailure}
            >
              <Activity size={17} />
              Detect Failure
            </button>

            <button
              className="warning-btn"
              onClick={containFailure}
              disabled={!detected}
            >
              <ShieldAlert size={17} />
              Contain Impact
            </button>

            <button
              className="success-btn"
              onClick={recoverService}
              disabled={!contained}
            >
              <RefreshCw size={17} />
              Recover Service
            </button>

            <button
              className="validate-btn"
              onClick={validateRecovery}
              disabled={!recovered}
            >
              <CheckCircle size={17} />
              Validate Recovery
            </button>

          </div>

          <div className="incident-box">

            <h3>
              <AlertTriangle size={19} />
              Incident Analysis
            </h3>

            {!incident ? (
              <p className="muted">
                No incidents detected. All services are operating normally.
              </p>
            ) : (
              <>
                <p>
                  <b>Detected issue:</b> Attendance synchronization has stopped.
                  Data is stale.
                </p>

                <p>
                  <b>Potential impact:</b> Eligibility Service and Hall Ticket
                  Service depend on attendance data.
                </p>

                <p>
                  <b>Containment:</b>{" "}
                  {contained
                    ? "Affected workflows blocked."
                    : "Waiting for containment."}
                </p>

                <p>
                  <b>Recovery:</b>{" "}
                  {recovered
                    ? "Attendance sync restarted; fresh data received."
                    : "Waiting for recovery."}
                </p>
              </>
            )}

          </div>
        </section>

        <section className="section">

          <div className="section-heading">
            <div>
              <h2>Service Dependencies</h2>
              <p>How services depend on each other</p>
            </div>
          </div>

          <div className="dependency">

            <div className="dep-node">
              Student Login
            </div>

            <div className="dep-arrow">↓</div>

            <div className={`dep-node ${incident ? "dep-alert" : ""}`}>
              Attendance Database {incident ? "⚠" : "✓"}
            </div>

            <div className="dep-arrow">↓</div>

            <div className="dep-children">

              <div className={`dep-node ${contained ? "dep-blocked" : ""}`}>
                Eligibility Service
              </div>

              <div className={`dep-node ${contained ? "dep-blocked" : ""}`}>
                Hall Ticket Service
              </div>

            </div>
          </div>
        </section>

        <section className="section">

          <div className="section-heading">
            <div>
              <h2>Recovery Activity Logs</h2>
              <p>System events and validation history</p>
            </div>

            <button
              className="reset-btn"
              onClick={resetDemo}
            >
              <RotateCcw size={15} />
              Reset Demo
            </button>
          </div>

          <div className="logs">

            {logs.map((log, index) => (
              <div className="log" key={index}>
                <Clock size={15} />
                <span>{log}</span>
              </div>
            ))}

          </div>
        </section>

        <footer>
          SentryFlow © 2026 · Digital Resilience & Recovery Platform
          <br />
          Backend: {backendConnected ? "Connected" : "Not connected"}
        </footer>

      </main>
    </div>
  );
}

export default App;
