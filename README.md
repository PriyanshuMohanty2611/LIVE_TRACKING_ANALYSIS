# AI-Powered Traffic Management & Incident Detection System

## 📌 Project Overview

> **🌐 Live Demo / Repository:** [LIVE_TRACKING_ANALYSIS](https://github.com/PriyanshuMohanty2611/LIVE_TRACKING_ANALYSIS)

The **AI-Powered Traffic Management System** is a real-time computer vision application designed to monitor traffic flow, classify vehicles, and automatically detect hazardous incidents. Built using **YOLOv8** for object detection and tracking, it processes video feeds to provide actionable insights such as vehicle counts, congestion levels, and alerts for collisions, fights, or fire outbreaks.

The system features a **FastAPI backend** for efficient processing and a modern **React frontend** for visualizing live video, analytics, and alerts. Data is persisted in a **PostgreSQL** database for historical analysis.

---

## 🛠 Tech Stack

### Backend

- **Language**: Python 3.9+
- **Core AI**: [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics) (Object Detection & Tracking)
- **Image Processing**: OpenCV (cv2)
- **API Framework**: FastAPI (High-performance Async Web Framework)
- **Database**: PostgreSQL (via SQLAlchemy)
- **Libraries**: NumPy, Uvicorn, Websockets

### Frontend

- **Framework**: React.js (Vite)
- **Styling**: Modern CSS (Dark Theme, Glassmorphism)
- **State Management**: React Hooks (useState, useEffect)
- **Communication**: WebSockets (Real-time Video streaming & Data synchronization)

---

## 🏗 Architecture

```mermaid
graph TD
    A[Camera/Video Source] -->|RTSP/File| B[FastAPI Server]
    B -->|Frames| C{YOLOv8 Model}
    C -->|Detections| D[Logic Engine]
    D -->|Vehicle Counts & congestion| E[Traffic Stats]
    D -->|Collision/Fight/Fire| F[Incident Detection]
    E & F -->|JSON + Processed Frame| G[WebSocket Handler]
    E & F -->|Structured Data| H[(PostgreSQL Database)]
    G -->|Real-time Feed| I[React Frontend]
```

### Data Flow

1.  **Ingestion**: Video frames are captured and sent to the backend.
2.  **Processing**: YOLOv8 detects objects (people, cars, bikes). `ByteTrack` tracks them across frames.
3.  **Logic**:
    - **Counting**: Unique IDs are counted per category (Person, Two-wheeler, Car, Heavy).
    - **Filtering**: Riders on bikes are distinguished from pedestrians.
    - **Incidents**: Heuristics (IoU, Histogram analysis) detect Collisions, Fights, and Fire.
4.  **Storage**: Aggregated stats are saved to PostgreSQL every second.
5.  **Visualization**: Annotated frames and stats are sent to the Frontend via WebSockets.

---

## ✅ What We Have Done (Features)

- [x] **Real-time Vehicle Counting**: Accurately counts Cars, Bikes, Heavy Vehicles, and Pedestrians.
- [x] **Congestion Analysis**: Categorizes flow as Free, Moderate, or Heavy Jam based on a weighted score.
- [x] **Smart Tracking**: Uses ByteTrack for stable ID tracking across frames.
- [x] **Rider vs. Pedestrian Logic**: Filters out people riding bikes from pedestrian counts.
- [x] **Incident Detection**:
  - **Collision**: Detects vehicle overlaps (Intersection over Union > 0.45) persisting for ~2 seconds.
  - **Fights**: Detects people gathering/overlapping closely (IoU > 0.35).
  - **Fire**: Uses HSV color masking to detect fire-like signatures.
- [x] **Database Integration**: Logs traffic stats and incidents to PostgreSQL.
- [x] **Interactive Dashboard**: Play/Pause video, toggle Overlays, and view live charts.

---

## 🚀 Feasibility & Viability

### Feasibility (Technical)

- **High**: The use of YOLOv8n (Nano) ensures the model runs efficiently on consumer GPUs (GTX 1650/RTX 3050) or even strong CPUs.
- **Scalability**: The architecture decouples the AI engine from the UI, allowing multiple cameras to be processed by parallel backend workers.

### Viability (Business/Usage)

- **Urban Planning**: Historical data in PostgreSQL helps city planners analyze peak hours.
- **Safety**: Instant incident detection can reduce emergency response times.
- **Cost-Effective**: Can run on existing CCTV infrastructure without expensive sensors.

---

## ⚖️ Advantages & Disadvantages

### Advantages

1.  **Non-Intrusive**: No road sensors required; works with visual data.
2.  **Multi-Tasking**: Counts vehicles AND detects crimes/accidents simultaneously.
3.  **Real-Time**: Low latency (<100ms) processing suitable for live monitoring.
4.  **Extensible**: Easy to retrain YOLO for new classes (e.g., ambulances, potholes).

### Disadvantages

1.  **Occlusion**: Heavy traffic can hide smaller vehicles.
2.  **Night/Weather**: Standard visible-light cameras struggle in rain or low light (requires Thermal/IR cameras).
3.  **Heuristics**: Basic collision detection via overlap (IoU) can have false positives (e.g., cars waiting at a red light close to each other).

---

## 🔮 Future Scope (What to Add)

1.  **Alert System**: Integrate SMS/Email/Telegram API to notify authorities on "Fire" or "Fight".
2.  **License Plate Recognition (ANPR)**: Add a secondary model to read plates of violating vehicles.
3.  **Speed Estimation**: Calibrate camera perspective to estimate vehicle speed in km/h.
4.  **Advanced Fire AI**: Replace color masking with a trained Fire Detection Model for better accuracy.
5.  **Cloud Dashboard**: Deploy the frontend to the cloud and centralize data from multiple intersections.

---

## 📦 Database Schema

**Table: `traffic_logs`**

- `id`, `timestamp`
- `person_count`, `two_wheeler_count`, `car_count`, `heavy_count`
- `congestion_status`, `congestion_score`

**Table: `incidents`**

- `id`, `timestamp`
- `incident_type` (collision, fight, fire)
- `details`

---

## 🏃‍♂️ How to Run

1. **Setup Database**:
   - Ensure PostgreSQL is running.
   - Create a DB named `traffic_db` (or update `DATABASE_URL` in `backend/database.py`).
2. **Backend**:
   ```bash
   cd backend
   pip install ultralytics fastapi uvicorn websockets sqlalchemy psycopg2-binary
   uvicorn main:app --reload
   ```
3. **Frontend**:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
