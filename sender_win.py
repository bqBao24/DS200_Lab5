import json
import time
import socket
import base64
import cv2 as cv

class config:
    receiver_host = "0.0.0.0" 
    receiver_port = 6100

def connectTCP():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((config.receiver_host, config.receiver_port))
    s.listen(1)
    print(f"[Windows] Dang cho Spark ket noi o cong {config.receiver_port}")
    
    connection, address = s.accept()
    print(f"[Windows] Da ket noi thanh cong voi Spark tu cong: {address}")
    return connection

cap = cv.VideoCapture(0)
if not cap.isOpened():
    print("Khong the mo webcam tren Windows")
    exit()

tcp_connection = connectTCP()

try:
    print("[Windows] Bat dau streaming sang Spark")
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        success, encoded_image = cv.imencode('.jpg', frame)
        if success:
            blob_base64 = base64.b64encode(encoded_image.tobytes()).decode('utf-8')
            
            data_to_send = {
                "timestamp": time.time(),
                "image_data": blob_base64
            }
            
            packet = json.dumps(data_to_send) + "\n"
            tcp_connection.sendall(packet.encode('utf-8'))
            
        cv.imshow("Sender Camera (Windows)", frame)
        
        if cv.waitKey(30) & 0xFF == ord('q'):
            break

except Exception as e:
    print(f"Bi ngat ket noi: {e}")

finally:
    cap.release()
    cv.destroyAllWindows()
    tcp_connection.close()
    print("[Windows] Da dong sever")