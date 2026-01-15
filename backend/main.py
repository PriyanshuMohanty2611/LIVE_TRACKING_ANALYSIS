from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import cv2
import numpy as np
import base64
import asyncio
import time
from logic import TrafficAnalyzer
from database import init_db, SessionLocal, TrafficLog, Incident

app = FastAPI()

# Enable CORS for React
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Database on Startup
@app.on_event("startup")
def startup_event():
    init_db()

# Initialize Analyzer (Lazy load or global)
# Using 'yolov8n.pt' which will auto-download if not present.
# For Custom detected, change to 'best.pt' after training.
analyzer = TrafficAnalyzer(model_path='yolov8n.pt') 

@app.get("/")
def read_root():
    return {"message": "YOLOv8 Traffic API is running"}

@app.websocket("/ws/video")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    print("Client connected")
    
    last_log_time = 0
    
    try:
        while True:
            # Receive image bytes from client (base64 encoded)
            data = await websocket.receive_text()
            
            # Decode image
            if not data.startswith("data:image"):
                continue
                
            header, encoded = data.split(",", 1)
            image_bytes = base64.b64decode(encoded)
            np_arr = np.frombuffer(image_bytes, np.uint8)
            frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
            
            if frame is None:
                continue

            # Process Frame
            processed_frame, stats = analyzer.process_frame(frame)
            
            # --- DATABASE LOGGING (Throttled to ~1 sec) ---
            current_time = time.time()
            if current_time - last_log_time > 1.0:
                try:
                    db = SessionLocal()
                    # Log Traffic Stats
                    log_entry = TrafficLog(
                        person_count=stats['current']['person'],
                        two_wheeler_count=stats['current']['two_wheeler'],
                        car_count=stats['current']['car'],
                        heavy_count=stats['current']['heavy'],
                        congestion_status=stats['congestion'],
                        congestion_score=stats['score']
                    )
                    db.add(log_entry)
                    
                    # Log Incidents (Only if active)
                    for inc_type, is_active in stats['incidents'].items():
                        if is_active:
                            # creating separate entry for each active incident
                            db.add(Incident(incident_type=inc_type, details=f"Detected during {stats['congestion']} flow"))
                            
                    db.commit()
                    db.close()
                    last_log_time = current_time
                except Exception as e:
                    print(f"Database Error: {e}")
            # -----------------------------------------------

            # Encode back to base64
            _, buffer = cv2.imencode('.jpg', processed_frame)
            encoded_image = base64.b64encode(buffer).decode('utf-8')
            
            # Send result
            response = {
                "image": f"data:image/jpeg;base64,{encoded_image}",
                "stats": stats
            }
            await websocket.send_json(response)
            
    except WebSocketDisconnect:
        print("Client disconnected")
    except Exception as e:
        print(f"Error: {e}")
        await websocket.close()
