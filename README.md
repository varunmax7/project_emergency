# AlertAI 🚨

**AlertAI** is a next-generation Emergency Response and Hazard Management System designed to bridge the gap between citizens and emergency services. Built with a focus on speed, accessibility, and operational intelligence, AlertAI allows for real-time hazard reporting and efficient responder mobilization.

---

## 🚀 Key Features

### 👤 For Citizens
*   **Intelligent Hazard Reporting**: Report fires, medical emergencies, crimes, or accidents with a few clicks.
*   **Voice-Activated SOS**: A panic-friendly voice SOS feature that transcribes emergency descriptions and extracts categories automatically using speech recognition.
*   **Real-time Tracking**: See the status of reported incidents and the arrival of help.
*   **Community Initiatives**: Participate in organization-led initiatives like beach cleanups, tree planting, and city cleaning.

### 🚑 For Responders
*   **Advanced Mission Dashboard**: Modern interface for managing assignments with real-time status updates (Accept, En Route, On Scene, Complete).
*   **Operational Transparency**: Live geolocation updates sent to the central system every minute.
*   **Navigation Integration**: Direct links to OpenStreetMap for precise location guidance.
*   **Availability Management**: Toggle between 'Available', 'Busy', and 'Offline' to manage dispatching.

### 📊 For Analysts & Admins
*   **Incident Lifecycle Management**: Approve, assign, and track incidents from report to resolution.
*   **Leaderboard & Gamification**: Tracking responder performance with points and badges to encourage excellence.
*   **Comprehensive Data View**: Detailed maps and charts to identify incident hotspots and response efficiency.

---

## 🛠️ Tech Stack

*   **Backend**: Python / Flask
*   **Database**: SQLAlchemy (Support for PostgreSQL / SQLite)
*   **Frontend**: HTML5, Vanilla CSS3, JavaScript (ES6+)
*   **APIs & Services**: 
    *   **Web Speech API**: For Voice SOS transcription.
    *   **Geolocation API**: For real-time tracking.
    *   **OpenStreetMap**: For map visualization and navigation.
*   **PWA**: Service Workers and Manifest included for offline capabilities and mobile installation.

---

## 📥 Installation

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/your-username/alertai.git
    cd alertai
    ```

2.  **Create a Virtual Environment**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Initialize the Database**
    ```bash
    # Ensure you have your database URL configured in app.py or .env
    python3 setup_db.py
    ```

5.  **Run the Application**
    ```bash
    python3 app.py
    ```
    The app will be available at `http://localhost:5001`.

---

## 🛡️ Role-Based Access

| Role | Access Level |
| :--- | :--- |
| **Citizen** | Report hazards, View community feed, Join initiatives. |
| **Responder** | View assignments, Update mission status, Manage availability. |
| **Admin** | Approve reports, Manually assign responders, System configuration. |
| **Analyst** | View global stats, hotspot maps, and performance metrics. |

---

## 🔮 Future Roadmap
- [ ] **AI-Powered Image Analysis**: Automatic verification of hazards using computer vision.
- [ ] **WhatsApp Integration**: Real-time notifications and incident acceptance via WhatsApp.
- [ ] **Predictive Alerting**: Using historical data to predict and alert high-risk areas.

---

## 📄 License
Distributed under the MIT License. See `LICENSE` for more information.

---
*Created with ❤️ by the AlertAI Team*
