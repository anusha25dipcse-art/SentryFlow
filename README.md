# SentryFlow – Digital Resilience Platform

## About the Project

SentryFlow is a Digital Resilience Platform developed to monitor, detect, contain, and recover failures in critical digital services.

The project demonstrates how a system can return an HTTP 200 success response even when the actual database update has failed.

SentryFlow identifies silent synchronization failures, detects data inconsistencies, prevents dependent services from using unreliable data, and restores the system through a recovery process.

The project uses a simulated student attendance management system for demonstration.

## Problem Statement

In digital applications, a successful API response does not always guarantee that the database has been updated correctly.

For example:
- A student's attendance is updated in the source system.
- The application returns a successful response.
- The database still contains the old attendance value.
- Eligibility and Hall Ticket services may use outdated information.

This can lead to incorrect decisions and unreliable services.

## Proposed Solution

SentryFlow provides a monitoring and recovery mechanism that:

1. Monitors critical services.
2. Detects mismatches between source data and database records.
3. Identifies silent synchronization failures.
4. Marks unreliable attendance data as untrusted.
5. Blocks dependent services.
6. Synchronizes the latest attendance data.
7. Validates database records.
8. Restores affected services.

## Key Features

### 1. Student Login
- Student login using a student ID.
- Displays student profile information.
- Shows attendance details.

### 2. Attendance Monitoring
- Monitors student attendance records.
- Checks attendance consistency.
- Detects outdated database information.

### 3. Silent Synchronization Failure Detection
- Simulates a successful API response without updating the database.
- Detects the difference between source and database data.

### 4. Failure Containment
- Marks unreliable attendance data as untrusted.
- Blocks dependent Eligibility and Hall Ticket services.

### 5. Automated Recovery
- Synchronizes the latest attendance information.
- Updates database records.
- Restores affected services.

### 6. Final Validation
- Verifies updated attendance records.
- Checks service health.
- Refreshes student information and dashboard data.

### 7. Service Health Monitoring
Monitors:
- Login Service
- Attendance Service
- Eligibility Service
- Hall Ticket Service

### 8. Incident Management
- Displays detected incidents.
- Tracks incident status.
- Shows recovery activities.

### 9. Service Dependency Monitoring
Displays relationships between critical services and their dependencies.

### 10. Recovery Activity Logs
Maintains a record of detection, containment, recovery, and validation activities.

## Technologies Used

| Component | Technology |
|---|---|
| Frontend | React.js |
| Development Server | Vite |
| Styling | CSS |
| Icons | Lucide React |
| Backend | Python Flask |
| API | REST API |
| Database | SQLite |
| Background Monitoring | APScheduler |
| Machine Learning | Scikit-learn |

## Project Structure

```text
SentryFlow/
│
├── backend/
│   ├── app.py
│   ├── database.py
│   ├── services.py
│   ├── detector.py
│   ├── integration.py
│   ├── containment.py
│   ├── recovery.py
│   ├── attendance_validator.py
│   ├── attendance_integrity.py
│   ├── eligibility_predictor.py
│   └── sentryflow.db
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── main.jsx
│   ├── public/
│   ├── package.json
│   └── README.md
│
└── README.md
```

## Database

SentryFlow uses SQLite to store application data.

**Database file:** `sentryflow.db`

**Location:**

```text
backend/sentryflow.db
```

Main database tables:

| Table | Description |
|---|---|
| students | Student information |
| attendance_records | Attendance records |
| attendance_history | Attendance update history |
| incidents | Detected incidents |

## Running the Project

### Prerequisites

- Python
- Node.js
- npm
- Visual Studio Code
- Web browser

### Step 1: Start the Backend

Open a terminal:

```powershell
cd C:\SentryFlow\backend
```

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Run the backend:

```powershell
python app.py
```

Backend URL:

```text
http://127.0.0.1:5000
```

### Step 2: Start the Frontend

Open another terminal:

```powershell
cd C:\SentryFlow\frontend
```

Install dependencies if required:

```powershell
npm install
```

Start the frontend:

```powershell
npm run dev
```

Frontend URL:

```text
http://localhost:5173/
```

## Demonstration Workflow

1. Log in using a demo student ID.
2. View the student's attendance information.
3. Start the silent synchronization failure demonstration.
4. Observe the successful response with outdated database data.
5. Detect the attendance mismatch.
6. Contain the failure and block dependent services.
7. Start the recovery process.
8. Synchronize the latest attendance data.
9. Perform final validation.
10. Verify the updated student profile and healthy service status.

## Advantages

- Detects silent synchronization failures.
- Improves data integrity.
- Prevents unreliable data from reaching dependent services.
- Provides a structured recovery process.
- Monitors critical digital services.
- Provides centralized monitoring through a dashboard.

## Future Enhancements

- Integration with real institutional databases.
- Role-based access control.
- Real-time notifications.
- Advanced anomaly detection.
- Detailed audit reports.
- Cloud deployment.
- Additional service monitoring.

## Limitations

- The current project uses simulated student and attendance data.
- It is not connected to a real college attendance system.
- The demonstration runs in a local development environment.

## Conclusion

SentryFlow demonstrates that successful API responses alone cannot guarantee database consistency.

By combining service monitoring, data integrity verification, failure containment, and recovery, SentryFlow provides a demonstration of how digital services can become more reliable and resilient.

**Project:** SentryFlow – Digital Resilience Platform

**Domain:** Digital Resilience, Service Monitoring, Data Integrity and Recovery

**Project Type:** Academic / Hackathon Project

**Disclaimer:** This is a simulated academic demonstration and does not connect to a real institutional attendance system.
