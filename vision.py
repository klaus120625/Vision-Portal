from pathlib import Path
from ultralytics import YOLO
_detector=None
_classifier=None
def detect_objects(path):
    global _detector
    if _detector is None: _detector=YOLO("yolo11s.pt")
    result=_detector.predict(source=path,imgsz=960,conf=0.25,augment=True,verbose=False)[0]
    found=[]
    for box in result.boxes:
        found.append({"label":result.names[int(box.cls[0])],"confidence":float(box.conf[0])})
    output=Path(path).with_name(Path(path).stem+"_detected.jpg")
    result.save(filename=str(output))
    return found,str(output)
def classify_image(path):
    global _classifier
    if _classifier is None: _classifier=YOLO("yolo11n-cls.pt")
    result=_classifier.predict(source=path,imgsz=224,verbose=False)[0]
    return [{"label":result.names[int(i)],"confidence":float(result.probs.data[int(i)])} for i in result.probs.top5]
