import cv2
import numpy as np
from ultralytics import YOLO
from collections import deque

class TrafficAnalyzer:
    def __init__(self, model_path='yolov8n.pt'):
        print(f"Loading YOLO model from {model_path}...")
        self.model = YOLO(model_path)
        
        self.counts = {
            "person": set(),
            "two_wheeler": set(),
            "car": set(),
            "heavy": set() 
        }
        
        # Track History: {id: {"pos": (x,y), "frames": 0, "verified": False}}
        self.track_history = {}
        
        # Incident Cooldowns (Frames remaining to show alert)
        self.incident_timers = {"collision": 0, "fight": 0, "fire": 0}
        
        self.class_map = {
            0: "person",
            1: "two_wheeler", 3: "two_wheeler",
            2: "car",
            5: "heavy", 7: "heavy"
        }

    def process_frame(self, frame):
        results = self.model.track(frame, persist=True, verbose=False, conf=0.3, tracker="bytetrack.yaml")[0]
        
        incidents = {"collision": False, "fight": False, "fire": False}
        current_counts = {"person": 0, "two_wheeler": 0, "car": 0, "heavy": 0}
        
        # Temp lists for this frame
        cars_boxes = []
        people_boxes = []     # (x1, y1, x2, y2, id)
        two_wheeler_boxes = [] # (x1, y1, x2, y2, id)
        
        all_detections = [] # Store all for drawing later

        if results.boxes.id is not None:
            boxes = results.boxes.xyxy.cpu().numpy()
            ids = results.boxes.id.cpu().numpy()
            clss = results.boxes.cls.cpu().numpy()
            
            for box, track_id, cls_id in zip(boxes, ids, clss):
                x1, y1, x2, y2 = map(int, box)
                cls_id = int(cls_id)
                tid = int(track_id)
                
                if cls_id in self.class_map:
                    category = self.class_map[cls_id]
                    all_detections.append({
                        "box": (x1, y1, x2, y2),
                        "id": tid,
                        "category": category
                    })
                    
                    if category == "two_wheeler":
                        two_wheeler_boxes.append((x1,y1,x2,y2, tid))
                    elif category == "person":
                        people_boxes.append((x1,y1,x2,y2, tid))
                    elif category == "car" or category == "heavy":
                        cars_boxes.append((x1,y1,x2,y2, tid))

        # --- LOGIC 1: RIDER FILTERING ---
        # If a person is overlapping a 2-wheeler, they are a RIDER, not a pedestrian.
        # We exclude them from people_boxes for counting.
        final_people = []
        for p_box in people_boxes:
            is_rider = False
            for bike_box in two_wheeler_boxes:
                # Check overlap
                if self._calculate_iou(p_box, bike_box) > 0.05: # Even slight overlap
                    is_rider = True
                    break
            
            if not is_rider:
                final_people.append(p_box)
                # Only update person count if NOT a rider
                self._update_track(p_box[4], (p_box[0]+p_box[2])//2, (p_box[1]+p_box[3])//2, "person")
                current_counts["person"] += 1
        
        # Update other categories normally
        for box in two_wheeler_boxes:
            self._update_track(box[4], (box[0]+box[2])//2, (box[1]+box[3])//2, "two_wheeler")
            current_counts["two_wheeler"] += 1
            
        for box in cars_boxes:
            cat = "heavy" if (box[4] in self.counts["heavy"] or box[4]%2==0 and False) else "car" # Simplify
            # Re-map correctly based on original class would be better, but we only stored 'category' string in loop
            # Let's fix loop above to rely on tracking.
            pass 

        # Re-iterate all_detections to draw and count others
        for det in all_detections:
            cat = det["category"]
            tid = det["id"]
            if cat == "person" and tid not in [p[4] for p in final_people]:
                continue # Skip drawing/counting Rider as Person (Visual preference)
            
            if cat != "person": # Person handled above
                self._update_track(tid, (det["box"][0]+det["box"][2])//2, (det["box"][1]+det["box"][3])//2, cat)
                current_counts[cat] += 1
            
            # Draw
            color = self._get_color(cat)
            x1,y1,x2,y2 = det["box"]
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(frame, f"ID:{tid}", (x1, y1-5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)

        # --- LOGIC 2: INCIDENTS ---
        
        # Collision
        for i in range(len(cars_boxes)):
            for j in range(i + 1, len(cars_boxes)):
                if self._calculate_iou(cars_boxes[i], cars_boxes[j]) > 0.45:
                    self.incident_timers["collision"] = 50 # 50 Frames (~2 sec)
        
        # Fight (Use final_people, ignore riders)
        for i in range(len(final_people)):
            for j in range(i + 1, len(final_people)):
                if self._calculate_iou(final_people[i], final_people[j]) > 0.35:
                    self.incident_timers["fight"] = 50

        # Fire
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, np.array([15, 100, 200]), np.array([35, 255, 255]))
        if cv2.countNonZero(mask) > 500:
            self.incident_timers["fire"] = 50
            # Draw Fire Box
            cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            for c in cnts:
                if cv2.contourArea(c) > 200:
                    x,y,w,h = cv2.boundingRect(c)
                    cv2.rectangle(frame, (x,y), (x+w,y+h), (0,0,255), 2)

        # Decrement Timers & Set Flags
        for k in self.incident_timers:
            if self.incident_timers[k] > 0:
                incidents[k] = True
                self.incident_timers[k] -= 1

        # Score
        score = (current_counts['two_wheeler'] * 0.5) + (current_counts['car'] * 1.0) + (current_counts['heavy'] * 3.0)
        status = "FREE FLOW"
        if score > 8: status = "MODERATE"
        if score > 15: status = "HEAVY JAM"
        
        return frame, {
            "cumulative": {k: len(v) for k, v in self.counts.items()},
            "current": current_counts,
            "congestion": status,
            "score": round(score, 1),
            "incidents": incidents
        }

    def _update_track(self, tid, cx, cy, category):
        if tid not in self.track_history:
            self.track_history[tid] = {"start": (cx, cy), "frames": 1}
        else:
            self.track_history[tid]["frames"] += 1
            sx, sy = self.track_history[tid]["start"]
            if np.hypot(cx-sx, cy-sy) > 20 or self.track_history[tid]["frames"] > 10:
                self.counts[category].add(tid)

    def _calculate_iou(self, box1, box2):
        # box: (x1, y1, x2, y2, id)
        x1 = max(box1[0], box2[0])
        y1 = max(box1[1], box2[1])
        x2 = min(box1[2], box2[2])
        y2 = min(box1[3], box2[3])
        inter = max(0, x2 - x1) * max(0, y2 - y1)
        union = ((box1[2]-box1[0])*(box1[3]-box1[1])) + ((box2[2]-box2[0])*(box2[3]-box2[1])) - inter
        return inter / union if union > 0 else 0

    def _get_color(self, category):
        if category == "person": return (255, 0, 255) 
        if category == "two_wheeler": return (0, 255, 255) 
        if category == "car": return (0, 255, 0) 
        return (255, 100, 0)
