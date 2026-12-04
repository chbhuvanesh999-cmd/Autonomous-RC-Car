# Windows YOLOv8 camera detector

1. Install Python 3.10 or 3.11.
2. Create a virtual environment from the repository root:
   `py -3.11 -m venv yolo_env`
3. Install dependencies:
   `.yolo_env\Scripts\python.exe -m pip install -r requirements.txt`
4. Edit `yolo_phone.py`:
   - `STREAM_URL`: current IP Webcam URL ending in `/video`
   - `PI_IP`: current Raspberry Pi IP address
5. Run from repository root:
   `.yolo_env\Scripts\python.exe windows_yolo\yolo_phone.py`

Press Q in the video window to quit. The script sends detection JSON via UDP.