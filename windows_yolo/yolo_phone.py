"""
YOLOv8 phone-camera detector and UDP sender.

Edit STREAM_URL and PI_IP for the current network. This file is a reconstructed
starter; verify it with your actual IP Webcam app and Raspberry Pi before use.
"""
import json
import socket
import time

import cv2
from ultralytics import YOLO

STREAM_URL = "http://PHONE_IP:8080/video"
PI_IP = "RASPBERRY_PI_IP"
PI_PORT = 5006

MODEL_PATH = "yolov8n.pt"  # Ultralytics downloads this on first use
IMAGE_SIZE = 416
CONFIDENCE = 0.40
SEND_EVERY_FRAME = True

def main():
    model = YOLO(MODEL_PATH)
    udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    cap = None

    print("YOLO processing started. Press Q to quit.")
    try:
        while True:
            if cap is None or not cap.isOpened():
                if cap is not None:
                    cap.release()
                print(f"Connecting to Android phone camera: {STREAM_URL}")
                cap = cv2.VideoCapture(STREAM_URL)
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                if not cap.isOpened():
                    print("Camera connection failed. Retrying...")
                    time.sleep(2)
                    continue

            ok, frame = cap.read()
            if not ok:
                print("Camera frame unavailable. Reconnecting...")
                cap.release()
                cap = None
                time.sleep(1)
                continue

            height, width = frame.shape[:2]
            results = model.predict(
                source=frame,
                imgsz=IMAGE_SIZE,
                conf=CONFIDENCE,
                verbose=False,
            )
            detections = []
            for result in results:
                names = result.names
                if result.boxes is None:
                    continue
                for box in result.boxes:
                    xyxy = box.xyxy[0].cpu().tolist()
                    conf = float(box.conf[0].cpu())
                    cls_id = int(box.cls[0].cpu())
                    x1, y1, x2, y2 = [int(v) for v in xyxy]
                    detections.append({
                        "class_id": cls_id,
                        "class": str(names.get(cls_id, cls_id)),
                        "conf": conf,
                        "bbox": [x1, y1, x2, y2],
                        "center_x": (x1 + x2) / 2.0,
                    })
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    cv2.putText(
                        frame, f"{names.get(cls_id, cls_id)} {conf:.2f}",
                        (x1, max(20, y1 - 8)), cv2.FONT_HERSHEY_SIMPLEX,
                        0.55, (0, 255, 0), 2
                    )

            packet = {
                "source": "yolo_laptop",
                "timestamp": time.time(),
                "frame_width": width,
                "frame_height": height,
                "detections": detections,
            }
            try:
                udp.sendto(
                    json.dumps(packet).encode("utf-8"),
                    (PI_IP, PI_PORT)
                )
            except OSError as exc:
                print(f"UDP send failed: {exc}")

            cv2.imshow("YOLOv8 - Android IP Webcam", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    except KeyboardInterrupt:
        pass
    finally:
        if cap is not None:
            cap.release()
        udp.close()
        cv2.destroyAllWindows()
        print("YOLO stopped.")

if __name__ == "__main__":
    main()