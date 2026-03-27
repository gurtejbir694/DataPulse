# 🩺 DataPulse – Real-Time Data Quality Monitoring and Alerting System

## 📌 Overview

**DataPulse** is a real-time **DataOps-based** solution designed to **automate data quality checks**, **monitor machine responsiveness**, and **trigger threshold-based alerts** while providing actionable insights through an **interactive dashboard**.

The system validates incoming machine data against defined rules, detects anomalies, continuously monitors machine activity, and notifies stakeholders of potential issues—ensuring high data integrity and operational reliability.

---

## 🚀 Key Features

- ✅ Real-Time Data Validation — Detects null values, incorrect types, and irregular patterns.
- 🖥 Machine Monitoring — Identifies non-responsive machines within defined time thresholds.
- ✉️ Email Alerts — Notifies stakeholders when a machine goes down.
- 📊 Interactive Dashboard — Displays anomalies, status logs, and trends using Streamlit and Plotly.
- 🛡 Configurable Architecture — Uses environment variables for credentials and flexible settings.

---

## 🧰 Tech Stack

| Component                | Technology       | Purpose                                      |
|---------------------------|------------------|-----------------------------------------------|
| Database                  | PostgreSQL       | Storing machine data, anomalies, and status   |
| Programming Language      | Python           | Core automation and monitoring scripts       |
| Visualization Framework   | Streamlit        | Dashboard interface                           |
| Visualization Library     | Plotly           | Interactive charts                            |
| Configuration             | .env file        | Secure credential and settings management    |

---


## 🛠 Setup and Installation

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/DataPulse.git
cd DataPulse
```

### 2. Create and Activate Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate         # Windows
```

### 3. Install Dependencies
```bash
pip install -r configs/requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the project root with the following fields:
```

SMTP_SERVER=smtp.yourmail.com
SMTP_PORT=587
SMTP_EMAIL=your_email@example.com
SMTP_PASSWORD=your_email_password
ALERT_RECEIVER=receiver_email@example.com
```

### 5. Set Up PostgreSQL Database
```bash
# Login to PostgreSQL and create the database and schema
psql -U your_user
CREATE DATABASE machine;
\c machine
CREATE SCHEMA machine;
```

*(Tables will be created automatically or through initialization scripts.)*

---

## 🧪 Running the Project

### 1. Start Data Simulation
```bash
python src/import_machine_data2.py
```

### 2. Run Anomaly Detection
```bash
python src/check_machine_tags.py
```

### 3. Run Machine Monitoring and Alerting
```bash
python src/monitor_machines.py
```

### 4. Launch the Dashboard
```bash
streamlit run src/visualize_logs2.py
```

---

## 📈 Dashboard Features

- Real-time anomaly logs and responsiveness visualization
- Date and machine filters for focused analysis
- Alerts displayed with timestamps and machine IDs
- Interactive graphs powered by Plotly

---

## 🧠 Core Concepts Used

- DataOps pipeline design and automation
- Real-time data validation and monitoring
- Event-driven alerting with SMTP
- Interactive dashboards and visualization
- Secure configuration management with `.env` files

---

## 🧪 Hands-on Practice

During development, the following exercises were performed:
- Manual anomaly injection to test validation logic.
- Alert threshold tuning to optimize monitoring sensitivity.
- Dashboard interactivity testing with different filter scenarios.
- Full pipeline stress-testing with multiple simulated machines.

---

##  Dashboard Output Images

<img width="1206" height="450" alt="newplot" src="https://github.com/user-attachments/assets/fabdc7ed-0db0-43a6-a831-1451f5a12498" />

<img width="1206" height="450" alt="newplot2" src="https://github.com/user-attachments/assets/07e35a45-5b51-4dfd-9282-6e76760a0853" />

<img width="1206" height="450" alt="newplot3" src="https://github.com/user-attachments/assets/013470e5-dd02-4889-8749-73baec1f0503" />

<img width="1206" height="450" alt="newplot4" src="https://github.com/user-attachments/assets/ead9213b-ed29-41a5-8141-83b77b31b75f" />

---

## Intership Completion Certificate

<img width="612" height="792" alt="0" src="https://github.com/user-attachments/assets/bdcff54d-967e-4d36-ad97-6f4e0dda943d" />








