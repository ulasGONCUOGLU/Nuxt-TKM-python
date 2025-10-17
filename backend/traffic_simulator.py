# backend/traffic_simulator.py
import requests
import time
import random
import threading
from datetime import datetime

class TrafficSimulator:
    def __init__(self, base_url="http://localhost:7000", edge_url="http://localhost:6000"):
        self.base_url = base_url
        self.edge_url = edge_url
        self.running = False
        
    def send_sensor_data(self, intersection_id, loops, rfid=0, queue_length=0):
        """Sensör verisi gönder"""
        payload = {
            "intersection_id": intersection_id,
            "loops": loops,
            "rfid": rfid,
            "queue_length": queue_length
        }
        
        try:
            response = requests.post(f"{self.base_url}/sensor/update", json=payload)
            if response.status_code == 200:
                data = response.json()
                print(f"✅ [{datetime.now().strftime('%H:%M:%S')}] Sensör verisi gönderildi: {loops}")
                if data.get("plan"):
                    print(f"   📋 Yeni plan: {data['plan']['phases']}")
                return True
            else:
                print(f"❌ Sensör verisi gönderilemedi: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Bağlantı hatası: {e}")
            return False
    
    def start_simulation(self, intersection_id="DNZ-Cinar-01", interval=60):
        """Trafik simülasyonunu başlat"""
        self.running = True
        print(f"🚦 Trafik simülasyonu başlatıldı: {intersection_id} (Her {interval}s)")
        
        while self.running:
            # Rastgele trafik verileri üret
            loops = {
                "l1": random.randint(5, 40),  # Kuzey-Güney
                "l2": random.randint(5, 40)   # Doğu-Batı
            }
            rfid = random.randint(0, 2)  # RFID tespit
            queue_length = random.randint(0, 15)
            
            # Veriyi gönder
            self.send_sensor_data(intersection_id, loops, rfid, queue_length)
            
            # Bekle
            time.sleep(interval)
    
    def stop_simulation(self):
        """Simülasyonu durdur"""
        self.running = False
        print("🛑 Trafik simülasyonu durduruldu")

def main():
    simulator = TrafficSimulator()
    
    try:
        # Simülasyonu başlat (60 saniye aralıklarla)
        simulator.start_simulation(interval=60)
    except KeyboardInterrupt:
        simulator.stop_simulation()

if __name__ == "__main__":
    main()