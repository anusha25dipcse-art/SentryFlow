
import { useState, useEffect } from "react";
import {
  ShieldCheck, Activity, Server, AlertTriangle,
  CheckCircle, RefreshCw, ShieldAlert, Clock,
  Network, RotateCcw
} from "lucide-react";
import "./App.css";

const API = "http://127.0.0.1:5000";

const initialServices = [
  { id: "login", name: "Student Login", backendName: "Login Service", status: "HEALTHY", detail: "Authentication service" },
  { id: "attendance", name: "Attendance Database", backendName: "Attendance Service", status: "HEALTHY", detail: "Attendance synchronization" },
  { id: "eligibility", name: "Eligibility Service", backendName: "Eligibility Service", status: "HEALTHY", detail: "Exam eligibility checking" },
  { id: "hall_ticket", name: "Hall Ticket Service", backendName: "Hall Ticket Service", status: "HEALTHY", detail: "Hall ticket generation" }
];

const sampleRecords = [
  {
    student_id: "S101",
    total_classes: 20,
    attended_classes: 18
  }
];

async function apiRequest(endpoint, options = {}) {
  const response = await fetch(`${API}${endpoint}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {})
    }
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.error || data.message || "Backend request failed");
  }

  return data;
}

function mapBackendServices(data) {
  return initialServices.map(original => {
    const found = data.find(
      item => item.service_name === original.backendName
    );

    return {
      ...original,
      status: found?.status || "UNKNOWN",
      responseTime: found?.response_time_ms ?? null
    };
  });
}

function displayStatus(status) {
  const labels = {
    HEALTHY: "Healthy",
    FAILED: "Failed",
    BLOCKED: "Blocked",
    UNTRUSTED: "Untrusted",
    UNKNOWN: "Unknown"
  };

  return labels[status] || status;
}

function App() {
  const [services, setServices] = useState(initialServices);
  const [incident, setIncident] = useState(false);
  const [detected, setDetected] = useState(false);
  const [contained, setContained] = useState(false);
  const [recovered, setRecovered] = useState(false);
  const [backendConnected, setBackendConnected] = useState(false);
  const [loading, setLoading] = useState(false);

  const [attendanceInput, setAttendanceInput] = useState("75");
  const [eligibilityResult, setEligibilityResult] = useState(null);
  const [eligibilityError, setEligibilityError] = useState("");
  const [eligibilityLoading, setEligibilityLoading] = useState(false);
  const [activePage, setActivePage] = useState("dashboard");
  const [validationReport, setValidationReport] = useState(null);

  const [logs, setLogs] = useState([
    "System started successfully.",
    "Connecting to SentryFlow backend..."
  ]);

  const addLog = (message) => {
    setLogs(prev => [
      `${new Date().toLocaleTimeString()} — ${message}`,
      ...prev
    ]);
  };

  const refreshServices = async () => {
    const data = await apiRequest("/api/services");
    setServices(mapBackendServices(data));
    setBackendConnected(true);
    return data;
  };

  const refreshIncidents = async () => {
    const data = await apiRequest("/api/incidents");
    setIncident(data.some(item => item.status === "OPEN"));
    return data;
  };

  useEffect(() => {
    const connectBackend = async () => {
      try {
        await apiRequest("/api/health");
        await refreshServices();
        await refreshIncidents();
        addLog("Connected to Flask backend successfully.");
      } catch (error) {
        setBackendConnected(false);
        addLog(`Backend connection failed: ${error.message}`);
      }
    };

    connectBackend();
  }, []);

  const simulateFailure = async () => {
    setLoading(true);

    try {
      await apiRequest(
        `/api/services/${encodeURIComponent("Attendance Service")}/simulate`,
        {
          method: "POST",
          body: JSON.stringify({
            status: "FAILED",
            response_time_ms: 150
          })
        }
      );

      await refreshServices();

      setIncident(true);
      setDetected(false);
      setContained(false);
      setRecovered(false);
      setValidationReport(null);

      addLog("Attendance Service failure simulated through Flask backend.");
    } catch (error) {
      addLog(`Simulation failed: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const detectFailure = async () => {
    setLoading(true);

    try {
      const result = await apiRequest("/api/monitor");

      await refreshServices();
      await refreshIncidents();

      if (result.incidents_detected > 0) {
        setIncident(true);
        setDetected(true);

        addLog(`${result.incidents_detected} incident(s) detected by backend.`);
        addLog("Impact identified: Attendance-dependent workflows need protection.");
      } else {
        setDetected(false);
        addLog("No active failures detected by backend monitoring.");
      }
    } catch (error) {
      addLog(`Detection failed: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const containFailure = async () => {
    if (!detected) return;

    setLoading(true);

    try {
      await apiRequest("/api/containment", {
        method: "POST",
        body: JSON.stringify({
          affected_services: ["eligibility", "hall_ticket"]
        })
      });

      await refreshServices();

      setContained(true);

      addLog("Backend containment completed.");
      addLog("Eligibility and Hall Ticket workflows have been blocked.");
    } catch (error) {
      addLog(`Containment failed: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const recoverService = async () => {
    if (!contained) return;

    setLoading(true);

    try {
      const result = await apiRequest("/api/recovery", {
        method: "POST",
        body: JSON.stringify({
          records: sampleRecords
        })
      });

      await refreshServices();

      if (result.success) {
        setRecovered(true);

        addLog("Backend recovery completed successfully.");
        addLog("Fresh attendance records were submitted for recovery.");
      } else {
        setRecovered(false);
        addLog("Recovery was not successful. Check backend results.");
      }
    } catch (error) {
      setRecovered(false);
      addLog(`Recovery failed: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const validateRecovery = async () => {
    if (!recovered) return;

    setLoading(true);
    setValidationReport(null);

    try {
      const result = await apiRequest("/api/attendance/validate", {
        method: "POST",
        body: JSON.stringify({
          records: sampleRecords
        })
      });

      await refreshServices();

      const isValid = result.validation?.valid === true;
      const errors = result.validation?.errors || [];

      setValidationReport({
        valid: isValid,
        errors,
        checkedAt: new Date().toLocaleTimeString()
      });

      if (isValid) {
        setIncident(false);
        setDetected(false);
        setContained(false);
        setRecovered(true);

        addLog("VALIDATION PASSED: Attendance records passed backend validation.");
        addLog("Attendance Service is healthy and eligibility predictions are available again.");
      } else {
        addLog("VALIDATION FAILED: Attendance records did not pass validation.");
      }
    } catch (error) {
      setValidationReport({
        valid: false,
        errors: [error.message],
        checkedAt: new Date().toLocaleTimeString()
      });
      addLog(`Validation failed: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const predictEligibility = async () => {
    setEligibilityLoading(true);
    setEligibilityResult(null);
    setEligibilityError("");

    try {
      const result = await apiRequest("/api/eligibility/predict", {
        method: "POST",
        body: JSON.stringify({
          attendance: attendanceInput
        })
      });

      setEligibilityResult(result.result);
      addLog(
        `Eligibility prediction: ${result.result.eligibility} (${result.result.attendance}% attendance).`
      );
    } catch (error) {
      setEligibilityError(error.message);
    } finally {
      setEligibilityLoading(false);
    }
  };

  const resetDemo = async () => {
    setLoading(true);

    try {
      for (const service of initialServices) {
        await apiRequest(
          `/api/services/${encodeURIComponent(service.backendName)}/simulate`,
          {
            method: "POST",
            body: JSON.stringify({
              status: "HEALTHY",
              response_time_ms: 120
            })
          }
        );
      }

      await refreshServices();

      // Clear dashboard incident and recovery states
      setIncident(false);
      setDetected(false);
      setContained(false);
      setRecovered(false);
      setValidationReport(null);
      setEligibilityResult(null);
      setEligibilityError("");

      setLogs([
        `${new Date().toLocaleTimeString()} — Demo reset through backend.`,
        "Service statuses refreshed."
      ]);

    } catch (error) {
      addLog(`Reset failed: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const healthyCount = services.filter(
    service => service.status === "HEALTHY"
  ).length;

  const activeCount = services.length - healthyCount;

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <ShieldCheck size={30} /> SentryFlow
        </div>

        <p className="side-label">MAIN MENU</p>

        <button type="button"
          type="button"
          className={`nav ${activePage === "dashboard" ? "active" : ""}`}
          onClick={() => setActivePage("dashboard")}
          style={{ width: "100%", border: 0, background: "transparent", textAlign: "left", cursor: "pointer", color: "inherit", font: "inherit" }}
        >
          <Activity size={18} /> Dashboard
        </button>

        <button type="button"
          type="button"
          className={`nav ${activePage === "services" ? "active" : ""}`}
          onClick={() => setActivePage("services")}
          style={{ width: "100%", border: 0, background: "transparent", textAlign: "left", cursor: "pointer", color: "inherit", font: "inherit" }}
        >
          <Server size={18} /> Services
        </button>

        <button type="button"
          type="button"
          className={`nav ${activePage === "dependencies" ? "active" : ""}`}
          onClick={() => setActivePage("dependencies")}
          style={{ width: "100%", border: 0, background: "transparent", textAlign: "left", cursor: "pointer", color: "inherit", font: "inherit" }}
        >
          <Network size={18} /> Dependencies
        </button>

        <button type="button"
          type="button"
          className={`nav ${activePage === "incidents" ? "active" : ""}`}
          onClick={() => setActivePage("incidents")}
          style={{ width: "100%", border: 0, background: "transparent", textAlign: "left", cursor: "pointer", color: "inherit", font: "inherit" }}
        >
          <AlertTriangle size={18} /> Incidents
        </button>

        <div className="sidebar-bottom">
          Digital Resilience Platform
          <br />
          Demo Environment
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div>
            <h1>
              {activePage === "dashboard" && "Resilience Dashboard"}
              {activePage === "services" && "Services"}
              {activePage === "dependencies" && "Service Dependencies"}
              {activePage === "incidents" && "Incident Management"}
            </h1>
            <p>
              Monitor, detect and recover critical digital services.
            </p>
          </div>

          <div className="live">
            <span />
            SYSTEM MONITORING
          </div>
        </header>

        <section className="welcome" hidden={activePage !== "dashboard"}>
          <div>
            <h2>Welcome to SentryFlow</h2>
            <p>
              Real-time service health and recovery management
            </p>
          </div>

          <ShieldCheck size={52} />
        </section>

        <section className="stats" hidden={activePage !== "dashboard"}>
          <div className="stat-card">
            <Server />
            <div>
              <h2>{services.length.toString().padStart(2, "0")}</h2>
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

        <section className="section" hidden={activePage !== "dashboard" && activePage !== "services"}>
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
                  ● {displayStatus(service.status).toUpperCase()}
                </span>

                {service.responseTime !== null && (
                  <p>Response: {service.responseTime} ms</p>
                )}
              </div>
            ))}
          </div>
        </section>

        <section className="section" hidden={activePage !== "dashboard" && activePage !== "services"}>
          <div className="section-heading">
            <div>
              <h2>Student Eligibility Prediction</h2>
              <p>Predict eligibility using student attendance and the trained ML model.</p>
            </div>
          </div>

          <div className="incident-box">
            <label htmlFor="attendanceInput">
              Enter Attendance Percentage
            </label>

            <input
              id="attendanceInput"
              type="number"
              min="0"
              max="100"
              value={attendanceInput}
              onChange={(e) => setAttendanceInput(e.target.value)}
              placeholder="Enter attendance (0–100)"
              style={{
                display: "block",
                marginTop: "12px",
                padding: "10px",
                width: "220px",
                border: "1px solid #ccc",
                borderRadius: "6px"
              }}
            />

            <button type="button"
              className="primary-btn"
              onClick={predictEligibility}
              disabled={
                eligibilityLoading ||
                !backendConnected ||
                attendanceInput.trim() === ""
              }
              style={{ marginTop: "12px" }}
            >
              {eligibilityLoading ? "Predicting..." : "Predict Eligibility"}
            </button>

            {eligibilityResult && (
              <p style={{ marginTop: "15px" }}>
                <b>Attendance:</b> {eligibilityResult.attendance}%
                <br />
                <b>Prediction:</b> {eligibilityResult.eligibility}
              </p>
            )}

            {eligibilityError && (
              <p style={{ color: "red", marginTop: "15px" }}>
                {eligibilityError}
              </p>
            )}
          </div>
        </section>

        <section className="section" hidden={activePage !== "dashboard" && activePage !== "incidents"}>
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
            <button type="button"
              className="danger-btn"
              onClick={simulateFailure}
              disabled={loading || !backendConnected}
            >
              <AlertTriangle size={17} />
              Simulate Failure
            </button>

            <button type="button"
              className="primary-btn"
              onClick={detectFailure}
              disabled={loading || !backendConnected}
            >
              <Activity size={17} />
              Detect Failure
            </button>

            <button type="button"
              className="warning-btn"
              onClick={containFailure}
              disabled={!detected || loading}
            >
              <ShieldAlert size={17} />
              Contain Impact
            </button>

            <button type="button"
              className="success-btn"
              onClick={recoverService}
              disabled={!contained || loading}
            >
              <RefreshCw size={17} />
              Recover Service
            </button>

            <button type="button"
              className="validate-btn"
              onClick={validateRecovery}
              disabled={!recovered || loading}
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
                  <b>Detected issue:</b> Attendance Service failure.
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
                    ? "Backend recovery completed."
                    : "Waiting for recovery."}
                </p>
              </>
            )}
          </div>

          {validationReport && (
            <div className="incident-box" style={{ marginTop: "16px", borderLeft: `4px solid ${validationReport.valid ? "#16a34a" : "#dc2626"}` }}>
              <h3>
                <CheckCircle size={19} />
                Recovery Validation Report
              </h3>
              <p>
                <b>Attendance data:</b>{" "}
                {validationReport.valid ? "Valid" : "Invalid"}
              </p>
              <p>
                <b>Attendance Service:</b>{" "}
                {validationReport.valid ? "Recovered and healthy" : "Requires attention"}
              </p>
              <p>
                <b>Eligibility predictions:</b>{" "}
                {validationReport.valid ? "Available again" : "Keep blocked until data is corrected"}
              </p>
              <p>
                <b>Checked at:</b> {validationReport.checkedAt}
              </p>
              {validationReport.valid ? (
                <p style={{ color: "#15803d", fontWeight: 600 }}>
                  Recovery validation completed successfully. The system is ready for eligibility predictions.
                </p>
              ) : (
                <div>
                  <b>Validation errors:</b>
                  <ul>
                    {validationReport.errors.map((error, index) => (
                      <li key={index}>{String(error)}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
        </section>

        <section className="section" hidden={activePage !== "dashboard" && activePage !== "dependencies"}>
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

        <section className="section" hidden={activePage !== "dashboard" && activePage !== "incidents"}>
          <div className="section-heading">
            <div>
              <h2>Recovery Activity Logs</h2>
              <p>System events and validation history</p>
            </div>

            <button type="button"
              className="reset-btn"
              onClick={resetDemo}
              disabled={loading || !backendConnected}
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
