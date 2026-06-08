import numpy as np
import json
import base64
import cv2 as cv
import os
from pyspark.sql import SparkSession
from pyspark.streaming import StreamingContext
from detect_object import detect_person

class config:
    stream_host = "localhost"  #192.xxx.xxx.xxx
    port = 6100

os.makedirs("json_output", exist_ok=True)

def process_image(item: dict):
    try:
        image_bytes = base64.b64decode(item["image_data"])
        nparr = np.frombuffer(image_bytes, np.uint8)
        frame = cv.imdecode(nparr, cv.IMREAD_COLOR)
        
        if frame is not None:
            timestamp = item["timestamp"]
            bboxes = detect_person(frame)
            
            # bb
            for box in bboxes:
                x = box["x"]
                y = box["y"]
                w = box["width"]
                h = box["height"]
                cv.rectangle(frame, (x, y), (x + w, y + h), color=(0, 255, 0), thickness=2)

            cv.imshow("Ket qua", frame)
            cv.waitKey(1)

            output_filename = f"json_output/{timestamp}.json"
            with open(output_filename, "w", encoding='utf-8') as f:
                json.dump({
                    "timestamp": timestamp,
                    "person_count": len(bboxes),
                    "bboxes": bboxes
                }, f, ensure_ascii=False, indent=4)
                
            print(f"[Spark] Da xu ly frame {timestamp} - Phat hien {len(bboxes)} nguoi")
            
    except Exception as e:
        print(f"[Spark] Loi khi xu ly frame: {e}")


spark = SparkSession.builder.appName("Person Counting Video Streaming").getOrCreate()
sc = spark.sparkContext
sc.setLogLevel("ERROR") 
ssc = StreamingContext(sc, 1)

print(f"[Spark] Dang ket noi toi window {config.stream_host}:{config.port}")
stream = ssc.socketTextStream(config.stream_host, config.port)
json_stream = stream.map(lambda payload: json.loads(payload))


def process_on_driver(time, rdd):
    records = rdd.collect()
    for item in records:
        process_image(item)
json_stream.foreachRDD(process_on_driver)

ssc.start()
ssc.awaitTermination()