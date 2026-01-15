import os
import requests
import yaml
import cv2
import numpy as np

# Base paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'datasets', 'traffic_accident')
IMAGES_DIR = os.path.join(DATA_DIR, 'images')
LABELS_DIR = os.path.join(DATA_DIR, 'labels')
ASSETS_DIR = os.path.join(BASE_DIR, 'assets')

def create_dirs():
    for d in [os.path.join(IMAGES_DIR, 'train'), os.path.join(IMAGES_DIR, 'val'),
              os.path.join(LABELS_DIR, 'train'), os.path.join(LABELS_DIR, 'val'),
              ASSETS_DIR]:
        os.makedirs(d, exist_ok=True)
    print("Directories created.")

def create_dummy_data():
    """
    Creates a simple synthetic dataset for 'Accident' class to verify the training pipeline works.
    In a real scenario, this would be replaced by real labelled images.
    """
    print("Creating dummy dataset for training testing...")
    
    # Create 10 dummy images/labels for train and 2 for val
    for split in ['train', 'val']:
        num_samples = 10 if split == 'train' else 2
        for i in range(num_samples):
            # Create a blank image with a red square (representing an incident)
            img = np.zeros((640, 640, 3), dtype=np.uint8)
            # Random background noise
            img[:] = np.random.randint(0, 255, (640, 640, 3), dtype=np.uint8)
            
            # Draw a 'car' (blue rect)
            cv2.rectangle(img, (100, 100), (200, 200), (255, 0, 0), -1)
            
            # Draw an 'accident' (red rect overlapping or messy)
            c_x, c_y = np.random.randint(200, 440), np.random.randint(200, 440)
            cv2.rectangle(img, (c_x, c_y), (c_x+100, c_y+100), (0, 0, 255), -1)
            
            # Save image
            img_path = os.path.join(IMAGES_DIR, split, f'dummy_{i}.jpg')
            cv2.imwrite(img_path, img)
            
            # Save label (class_id center_x center_y width height) (normalized)
            # Class 0: Accident (Let's assume we are training a custom model for just Accident, 
            # or fine-tuning. If we want to add to COCO, we need a different strategy, 
            # but usually for a custom task, we train on the custom class).
            # Let's say class 0 = Accident.
            
            # Normalized coords for the accident box
            norm_x = (c_x + 50) / 640
            norm_y = (c_y + 50) / 640
            norm_w = 100 / 640
            norm_h = 100 / 640
            
            label_path = os.path.join(LABELS_DIR, split, f'dummy_{i}.txt')
            with open(label_path, 'w') as f:
                f.write(f"0 {norm_x:.6f} {norm_y:.6f} {norm_w:.6f} {norm_h:.6f}\n")

    print("Dummy dataset created.")

def create_data_yaml():
    yaml_content = {
        'path': DATA_DIR,
        'train': 'images/train',
        'val': 'images/val',
        'names': {
            0: 'accident'
        }
    }
    
    with open(os.path.join(DATA_DIR, 'data.yaml'), 'w') as f:
        yaml.dump(yaml_content, f, default_flow_style=False)
    print("data.yaml created.")

def download_sample_video():
    # Attempt to download a public sample video if possible, else warn user
    # Using a known sample URL for testing (e.g., from a CDN or reliable source)
    # If this fails, we create a synthetic video.
    
    video_url = "https://github.com/intel-iot-devkit/sample-videos/raw/master/people-detection.mp4"
    save_path = os.path.join(ASSETS_DIR, 'sample_traffic.mp4')
    
    if not os.path.exists(save_path):
        try:
            print("Downloading distinct sample video...")
            response = requests.get(video_url, stream=True)
            if response.status_code == 200:
                with open(save_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=1024):
                        f.write(chunk)
                print("Sample video downloaded.")
            else:
                print("Failed to download video. Status:", response.status_code)
                _create_synthetic_video(save_path)
        except Exception as e:
            print(f"Error downloading video: {e}")
            _create_synthetic_video(save_path)
    else:
        print("Sample video already exists.")

def _create_synthetic_video(path):
    print("Creating synthetic video for testing...")
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(path, fourcc, 20.0, (640, 480))
    
    for _ in range(60): # 3 seconds
        frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        cv2.putText(frame, "SAMPLE VIDEO", (200, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        out.write(frame)
    out.release()
    print("Synthetic video created.")

if __name__ == "__main__":
    create_dirs()
    create_dummy_data()
    create_data_yaml()
    download_sample_video()
    print("Setup complete.")
