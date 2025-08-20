
import os
import time
import cv2
import numpy as np
import face_recognition
from imutils.video import VideoStream
from imutils.video import FPS
from pathlib import Path
from collections import OrderedDict
import imutils

# ----------------------- PARAMETERS -----------------------
MODEL_DIR = "models"
PROTO_PATH = os.path.join(MODEL_DIR, "deploy.prototxt.txt")
MODEL_PATH = os.path.join(MODEL_DIR, "res10_300x300_ssd_iter_140000.caffemodel")

KNOWN_FACES_DIR = "known_faces"   # masukkan jpg/png berlabel atau subfolder
TOLERANCE = 0.5                   # threshold embedding match (lebih kecil = lebih ketat)
FRAME_WIDTH = 800                 # lebar frame yang di-resize untuk real-time
DETECTION_CONFIDENCE = 0.5       # threshold untuk detektor DNN
USE_RECOGNITION = True           # False untuk deteksi saja
# ----------------------------------------------------------

# ----------------------- HELPERS ---------------------------
def load_detector(proto_path, model_path):
    if not os.path.exists(proto_path) or not os.path.exists(model_path):
        raise FileNotFoundError("Model detektor tidak ditemukan di folder 'models/'.")
    net = cv2.dnn.readNetFromCaffe(proto_path, model_path)
    return net

def load_known_faces(known_dir):
    known_encodings = []
    known_names = []
    p = Path(known_dir)
    if not p.exists():
        print(f"Folder '{known_dir}' tidak ditemukan. Buat dan tambahkan foto orang yang dikenali.")
        return known_encodings, known_names

    # Support: files at root OR subfolders
    for child in p.rglob("*"):
        if child.is_file() and child.suffix.lower() in [".jpg", ".jpeg", ".png"]:
            # derive name: if parent is known_faces, use filename without ext; else use parent folder name
            parent = child.parent
            if parent == p:
                name = child.stem
            else:
                name = parent.name
            image = face_recognition.load_image_file(str(child))
            encs = face_recognition.face_encodings(image)
            if len(encs) == 0:
                print(f"[WARN] Tidak ada wajah terdeteksi di {child}. Lewati.")
                continue
            # pakai encoding pertama
            known_encodings.append(encs[0])
            known_names.append(name)
            print(f"[INFO] Loaded {child} as {name}")
    print(f"[INFO] Total known faces loaded: {len(known_names)}")
    return known_encodings, known_names

# Simple centroid tracker (stabilkan id)
class CentroidTracker:
    def __init__(self, max_disappeared=40):
        self.nextObjectID = 0
        self.objects = OrderedDict()
        self.disappeared = OrderedDict()
        self.max_disappeared = max_disappeared

    def register(self, centroid):
        self.objects[self.nextObjectID] = centroid
        self.disappeared[self.nextObjectID] = 0
        self.nextObjectID += 1

    def deregister(self, objectID):
        del self.objects[objectID]
        del self.disappeared[objectID]

    def update(self, rects):
        # rects: list of bounding boxes (startX, startY, endX, endY)
        if len(rects) == 0:
            for objectID in list(self.disappeared.keys()):
                self.disappeared[objectID] += 1
                if self.disappeared[objectID] > self.max_disappeared:
                    self.deregister(objectID)
            return self.objects

        inputCentroids = np.zeros((len(rects), 2), dtype="int")
        for (i, (startX, startY, endX, endY)) in enumerate(rects):
            cX = int((startX + endX) / 2.0)
            cY = int((startY + endY) / 2.0)
            inputCentroids[i] = (cX, cY)

        if len(self.objects) == 0:
            for i in range(0, len(inputCentroids)):
                self.register(inputCentroids[i])
        else:
            objectIDs = list(self.objects.keys())
            objectCentroids = list(self.objects.values())
            # compute distance matrix
            D = np.linalg.norm(np.array(objectCentroids)[:, np.newaxis] - inputCentroids[np.newaxis, :], axis=2)
            rows = D.min(axis=1).argsort()
            cols = D.argmin(axis=1)[rows]

            usedRows, usedCols = set(), set()
            for (row, col) in zip(rows, cols):
                if row in usedRows or col in usedCols:
                    continue
                objectID = objectIDs[row]
                self.objects[objectID] = inputCentroids[col]
                self.disappeared[objectID] = 0
                usedRows.add(row)
                usedCols.add(col)

            unusedRows = set(range(0, D.shape[0])) - usedRows
            unusedCols = set(range(0, D.shape[1])) - usedCols

            for row in unusedRows:
                objectID = objectIDs[row]
                self.disappeared[objectID] += 1
                if self.disappeared[objectID] > self.max_disappeared:
                    self.deregister(objectID)

            for col in unusedCols:
                self.register(inputCentroids[col])

        return self.objects

# ----------------------------------------------------------

def main():
    print("[INFO] Loading detector model...")
    net = load_detector(PROTO_PATH, MODEL_PATH)

    known_encodings, known_names = load_known_faces(KNOWN_FACES_DIR) if USE_RECOGNITION else ([], [])

    print("[INFO] Starting video stream...")
    vs = VideoStream(src=0).start()
    time.sleep(1.0)
    fps = FPS().start()

    tracker = CentroidTracker(max_disappeared=30)
    last_ids_to_names = {}  # map ID -> last seen name (for smoothing)

    try:
        while True:
            frame = vs.read()
            if frame is None:
                break
            frame = imutils.resize(frame, width=FRAME_WIDTH)
            orig = frame.copy()
            (h, w) = frame.shape[:2]

            # Prepare blob for DNN detector
            blob = cv2.dnn.blobFromImage(cv2.resize(frame, (300, 300)), 1.0,
                                            (300, 300), (104.0, 177.0, 123.0))
            net.setInput(blob)
            detections = net.forward()

            rects = []
            faces_for_rec = []  # list of face bounding boxes for recognition
            for i in range(0, detections.shape[2]):
                confidence = detections[0, 0, i, 2]
                if confidence < DETECTION_CONFIDENCE:
                    continue
                box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
                (startX, startY, endX, endY) = box.astype("int")
                # pad clamping
                startX = max(0, startX)
                startY = max(0, startY)
                endX = min(w - 1, endX)
                endY = min(h - 1, endY)
                rects.append((startX, startY, endX, endY))
                faces_for_rec.append((startX, startY, endX, endY))

            # update tracker with rects
            objects = tracker.update(rects)

            # prepare recognition for each face (if enabled)
            names_for_rects = ["Unknown"] * len(rects)
            if USE_RECOGNITION and len(known_encodings) > 0 and len(faces_for_rec) > 0:
                # convert frame to RGB (face_recognition uses RGB)
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                # compute encodings for each bounding box
                encodings = []
                for (startX, startY, endX, endY) in faces_for_rec:
                    face = rgb[startY:endY, startX:endX]
                    try:
                        enc = face_recognition.face_encodings(face)
                        if len(enc) > 0:
                            encodings.append(enc[0])
                        else:
                            encodings.append(None)
                    except Exception as e:
                        encodings.append(None)
                        print("[WARN] face_recognition error:", e)

                # match encodings
                for idx, enc in enumerate(encodings):
                    if enc is None:
                        continue
                    # compute distances and pick best match
                    distances = face_recognition.face_distance(known_encodings, enc)
                    best_idx = np.argmin(distances)
                    if distances[best_idx] <= TOLERANCE:
                        names_for_rects[idx] = known_names[best_idx]
                    else:
                        names_for_rects[idx] = "Unknown"

            # draw results: match rects to tracker IDs
            for i, ((startX, startY, endX, endY), name_label) in enumerate(zip(rects, names_for_rects)):
                # find objectID whose centroid is nearest to this rect
                # simple heuristic: pick objectID whose centroid lies inside the rect (if any)
                assigned_id = None
                for objectID, centroid in objects.items():
                    cX, cY = centroid
                    if startX <= cX <= endX and startY <= cY <= endY:
                        assigned_id = objectID
                        break
                color = (0, 255, 0) if name_label != "Unknown" else (0, 165, 255)
                # smoothing: keep last known name for an ID if recognition temporarily failed
                if assigned_id is not None:
                    prev = last_ids_to_names.get(assigned_id)
                    if name_label == "Unknown" and prev is not None:
                        display_name = prev
                    else:
                        display_name = name_label
                        last_ids_to_names[assigned_id] = name_label
                else:
                    display_name = name_label

                label = f"ID {assigned_id if assigned_id is not None else '-'}: {display_name}"
                cv2.rectangle(frame, (startX, startY), (endX, endY), color, 2)
                cv2.putText(frame, label, (startX, startY - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

            # show FPS & instructions
            fps.update()
            info = [
                ("FPS", f"{fps.fps():.2f}"),
                ("Detections", f"{len(rects)}"),
                ("Recognition", "On" if USE_RECOGNITION else "Off"),
            ]
            y0 = 20
            for (i, (k, v)) in enumerate(info):
                text = f"{k}: {v}"
                cv2.putText(frame, text, (10, y0 + i * 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

            cv2.imshow("Advanced Face Detector", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == 27:
                break

    finally:
        fps.stop()
        cv2.destroyAllWindows()
        vs.stop()
        print("[INFO] Done.")

if __name__ == "__main__":
    main()
