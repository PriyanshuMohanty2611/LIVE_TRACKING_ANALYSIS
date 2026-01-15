import os
import sys
import subprocess

def install_and_run():
    # 1. Install (Binary Preference)
    print("Step 1: Installing Dependencies (Binary)...")
    packages = ["ultralytics", "opencv-python-headless", "numpy", "pandas", "pyyaml", "requests"]
    # Force binary only to avoid C++ build errors
    subprocess.check_call([sys.executable, "-m", "pip", "install"] + packages + ["--only-binary=:all:"])
    
    # 2. Run Logic
    print("Step 2: Starting Model Training...")
    trainer_code = r"""
import os
import shutil
import cv2
import numpy as np
import yaml
from ultralytics import YOLO

BASE_DIR = os.getcwd()
DATA_DIR = os.path.join(BASE_DIR, 'datasets', 'traffic_accident')
BACKEND_DIR = os.path.join(BASE_DIR, 'backend')

def run():
    print("Generating Dataset...")
    for split in ['train', 'val']:
        img_dir = os.path.join(DATA_DIR, 'images', split)
        lbl_dir = os.path.join(DATA_DIR, 'labels', split)
        os.makedirs(img_dir, exist_ok=True)
        os.makedirs(lbl_dir, exist_ok=True)
        
        num = 50 if split == 'train' else 10
        for i in range(num):
            img = np.full((640, 640, 3), 120, dtype=np.uint8)
            labels = []
            if np.random.rand() > 0.5:
                # Big Red Box for Accident
                cx, cy = np.random.randint(100, 500), np.random.randint(100, 500)
                cv2.rectangle(img, (cx, cy), (cx+100, cy+100), (0,0,255), -1)
                labels.append(f"0 {(cx+50)/640} {(cy+50)/640} {100/640} {100/640}")
            
            cv2.imwrite(os.path.join(img_dir, f'{i}.jpg'), img)
            with open(os.path.join(lbl_dir, f'{i}.txt'), 'w') as f:
                f.write("\n".join(labels))

    yaml_data = {'path': DATA_DIR, 'train': 'images/train', 'val': 'images/val', 'names': {0: 'accident'}}
    with open(os.path.join(DATA_DIR, 'data.yaml'), 'w') as f:
        yaml.dump(yaml_data, f)

    print("Training YOLO...")
    model = YOLO('yolov8n.pt')
    model.train(data=os.path.join(DATA_DIR, 'data.yaml'), epochs=3, imgsz=640, project='autotrain_runs', name='accident_run', exist_ok=True)
    
    os.makedirs(BACKEND_DIR, exist_ok=True)
    src = os.path.join('autotrain_runs', 'accident_run', 'weights', 'best.pt')
    dst = os.path.join(BACKEND_DIR, 'best.pt')
    if os.path.exists(src):
        shutil.copy(src, dst)
        print("SUCCESS: Model Exported!")
    else:
        print("ERROR: Weights not found.")

if __name__ == "__main__":
    run()
"""
    with open("trainer_worker.py", "w") as f:
        f.write(trainer_code)
        
    subprocess.check_call([sys.executable, "trainer_worker.py"])

if __name__ == "__main__":
    install_and_run()
