import socket
import json
import time
import random

def run_simulator():
    host, port = '127.0.0.1', 65432
    sensors = ["Temperature", "Pressure", "Vibration", "Speed", "Optical"]
    
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((host, port))
        s.listen(1)
        print(f"Simulator active on {port}...")
        conn, addr = s.accept()
        with conn:
            while True:
                for name in sensors:
                    # Normal range 20-80; 10% chance of an alarm spike (>90)
                    val = random.uniform(20, 80)
                    if random.random() > 0.90: val += 35 
                    
                    payload = {
                        "name": name,
                        "value": round(val, 2),
                        "timestamp": time.strftime("%H:%M:%S"),
                        "status": "OK" if random.random() > 0.05 else "Faulty"
                    }
                    conn.sendall((json.dumps(payload) + "\n").encode())
                time.sleep(0.5) # 2Hz Update rate [cite: 18]

if __name__ == "__main__":
    run_simulator()