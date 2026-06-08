import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import numpy as np

model_path = 'efficientdet_lite2.tflite'

BaseOptions = mp.tasks.BaseOptions
ObjectDetector = mp.tasks.vision.ObjectDetector
ObjectDetectorOptions = mp.tasks.vision.ObjectDetectorOptions
VisionRunningMode = mp.tasks.vision.RunningMode

options = ObjectDetectorOptions(
    base_options=BaseOptions(model_asset_path=model_path),
    max_results=100,
    score_threshold=0.5,
    running_mode=VisionRunningMode.IMAGE
)
detector = ObjectDetector.create_from_options(options)

def detect_person(frame: np.ndarray):
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame)
    result = detector.detect(mp_image)
    output = []

    for detection in result.detections:
        category = detection.categories[0].category_name
        if category == "person":
            bbox = detection.bounding_box
            output.append({
                "width": bbox.width,
                "height": bbox.height,
                "x": bbox.origin_x,
                "y": bbox.origin_y
            })
            
    return output