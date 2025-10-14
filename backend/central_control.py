# ============================================
# backend/central_control.py - GÜNCELLENDİ
# ============================================
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import socket
import time
from typing import Dict, Optional
from supabase import create_client, Client
from dotenv import load_dotenv
import os
from datetime import datetime

# Load environment variables
load_dotenv()

app = FastAPI()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Supabase client
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
print(f"Supabase URL: {SUPABASE_URL}")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Maestro connection
MAESTRO_HOST = "127.0.0.1"
MAESTRO_PORT = 5000

class SensorPayload(BaseModel):
    intersection_id: str
    loops: Dict[str, int] = {}
    rfid: int = 0
    occupancy: Optional[Dict[str, float]] = None
    queue_length: Optional[int] = None

def get_intersection_from_db(intersection_id: str):
    """Kavşak bilgilerini DB'den çek - TÜRKÇE TABLO"""
    try:
        response = supabase.table("kavsaklar").select(
            "*, kavsak_fazlari(*)"
        ).eq("kavsak_kodu", intersection_id).single().execute()
        
        if not response.data:
            return None
        
        return response.data
    except Exception as e:
        print(f"[DB ERROR] get_intersection: {e}")
        return None

def log_sensor_data(intersection_id: str, payload: SensorPayload, intersection_uuid: str):
    """Sensör verilerini DB'ye kaydet - TÜRKÇE TABLO"""
    try:
        # Faz bazlı verileri hazırla
        faz_verileri = {}
        for loop_id, count in payload.loops.items():
            # loop_id'yi phase'e map et (basit versiyon)
            faz_kodu = f"p{loop_id.replace('l', '')}"
            faz_verileri[faz_kodu] = {
                "sayi": count,
                "doluluk": payload.occupancy.get(loop_id, 0) if payload.occupancy else 0
            }
        
        # RFID için p3
        if payload.rfid > 0:
            faz_verileri["p3"] = {
                "sayi": payload.rfid,
                "oncelikli_arac": True
            }
        
        data = {
            "kavsak_id": intersection_uuid,
            "detektor_kodu": "central_system",
            "faz_verileri": faz_verileri,
            "arac_sayisi": sum(payload.loops.values()),
            "oncelikli_arac_sayisi": payload.rfid,
            "acil_arac_algilandi": payload.rfid > 0,
            "kuyruk_uzunlugu": payload.queue_length,
            "kayit_tarihi": datetime.utcnow().isoformat()
        }
        
        supabase.table("sensor_kayitlari").insert(data).execute()
        print(f"[DB] Sensor data logged for {intersection_id}")
    except Exception as e:
        print(f"[DB ERROR] log_sensor_data: {e}")

def save_signal_plan(intersection_uuid: str, plan: dict, counts: dict):
    """Sinyal planını DB'ye kaydet - TÜRKÇE TABLO"""
    try:
        data = {
            "kavsak_id": intersection_uuid,
            "plan_verisi": plan,
            "cevrim_suresi": plan.get("cycle", 90),
            "kayip_sure": plan.get("lost_time", 8),
            "faz_sureleri": plan.get("phases", {}),
            "mod": plan.get("mode", "uyarlamali"),
            "algoritma": "oransal",
            "uygulama_tarihi": datetime.utcnow().isoformat(),
            "uygulayan": "sistem"
        }
        
        supabase.table("sinyal_planlari").insert(data).execute()
        print(f"[DB] Signal plan saved for intersection")
    except Exception as e:
        print(f"[DB ERROR] save_signal_plan: {e}")

def log_system_event(intersection_uuid: Optional[str], event_type: str, 
                     severity: str, title: str, description: str, event_data: dict = None):
    """Sistem olaylarını logla - TÜRKÇE TABLO"""
    try:
        data = {
            "kavsak_id": intersection_uuid,
            "olay_tipi": event_type,
            "onem_derecesi": severity,
            "baslik": title,
            "aciklama": description,
            "olay_verisi": event_data or {},
            "durum": "acik"
        }
        
        supabase.table("sistem_olaylari").insert(data).execute()
        print(f"[DB] System event logged: {title}")
    except Exception as e:
        print(f"[DB ERROR] log_system_event: {e}")

def compute_plan(intersection_data: dict, counts: dict):
    """Adaptif plan hesapla - TÜRKÇE ALAN İSİMLERİ"""
    fazlar_verisi = intersection_data.get("kavsak_fazlari", [])
    cevrim = intersection_data.get("cevrim_suresi", 90)
    kayip_sure = intersection_data.get("kayip_sure", 8)
    
    # Faz tanımları dictionary oluştur
    faz_tanimlari = {}
    faz_kodlari = []
    for faz in fazlar_verisi:
        faz_kodu = faz["faz_kodu"]
        faz_kodlari.append(faz_kodu)
        faz_tanimlari[faz_kodu] = {
            "min": faz.get("min_yesil", 8),
            "max": faz.get("max_yesil", 50)
        }
    
    toplam_arac = sum(counts.values())
    if toplam_arac == 0:
        toplam_arac = len(counts)
        for k in counts:
            counts[k] = 1
    
    kullanilabilir_sure = cevrim - kayip_sure
    ham_sureler = {}
    
    for faz_kodu in faz_kodlari:
        faz_arac_sayisi = counts.get(faz_kodu, 0)
        pay = faz_arac_sayisi / toplam_arac
        yesil_sure = round(pay * kullanilabilir_sure)
        
        # min/max sınır kontrolü
        yesil_sure = max(faz_tanimlari[faz_kodu]["min"], 
                        min(faz_tanimlari[faz_kodu]["max"], yesil_sure))
        ham_sureler[faz_kodu] = int(yesil_sure)
    
    # Yuvarlama farkını dengele
    fark = kullanilabilir_sure - sum(ham_sureler.values())
    sirali_fazlar = sorted(faz_kodlari, key=lambda x: ham_sureler[x], reverse=True)
    indeks = 0
    
    while fark != 0 and indeks < 1000:
        faz_kodu = sirali_fazlar[indeks % len(sirali_fazlar)]
        aday_sure = ham_sureler[faz_kodu] + (1 if fark > 0 else -1)
        
        if faz_tanimlari[faz_kodu]["min"] <= aday_sure <= faz_tanimlari[faz_kodu]["max"]:
            ham_sureler[faz_kodu] = aday_sure
            fark += -1 if fark > 0 else 1
        indeks += 1
    
    plan = {
        "kavsak_kodu": intersection_data["kavsak_kodu"],
        "zaman_damgasi": int(time.time()),
        "cycle": cevrim,
        "lost_time": kayip_sure,
        "phases": ham_sureler,
        "mode": "uyarlamali"
    }
    
    return plan

def push_to_maestro(plan):
    """Planı Maestro'ya gönder"""
    try:
        data = (str(plan).replace("'", '"') + "\n").encode()
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        sock.connect((MAESTRO_HOST, MAESTRO_PORT))
        sock.sendall(data)
        resp = sock.recv(4096)
        sock.close()
        return True, resp.decode(errors="ignore").strip()
    except Exception as e:
        return False, str(e)

@app.post("/sensor/update")
def sensor_update(payload: SensorPayload):
    """Sensör güncelleme endpoint'i"""
    kavsak_kodu = payload.intersection_id
    
    # DB'den kavşak bilgilerini çek
    kavsak_verisi = get_intersection_from_db(kavsak_kodu)
    
    if not kavsak_verisi:
        log_system_event(
            None, "ariza", "hata",
            f"Bilinmeyen kavşak: {kavsak_kodu}",
            f"Sensör güncellemesi bilinmeyen kavşak için alındı",
            {"kavsak_kodu": kavsak_kodu}
        )
        raise HTTPException(status_code=404, detail="Bilinmeyen kavsak_kodu")
    
    kavsak_uuid = kavsak_verisi["id"]
    
    # Sensör verilerini logla
    log_sensor_data(kavsak_kodu, payload, kavsak_uuid)
    
    # Counts map et (loops -> phases)
    sayilar = {}
    sayilar["p1"] = int(payload.loops.get("l1", 0))
    sayilar["p2"] = int(payload.loops.get("l2", 0))
    sayilar["p3"] = int(payload.rfid)
    
    # Plan hesapla
    plan = compute_plan(kavsak_verisi, sayilar)
    
    # Planı DB'ye kaydet
    save_signal_plan(kavsak_uuid, plan, sayilar)
    
    # Maestro'ya gönder
    ok, resp = push_to_maestro(plan)
    
    if not ok:
        log_system_event(
            kavsak_uuid, "baglanti_kesildi", "hata",
            "Maestro bağlantısı başarısız",
            f"Maestro'ya plan gönderilemedi: {resp}",
            {"plan": plan, "hata": resp}
        )
    
    return {
        "ok": ok,
        "maestro_response": resp,
        "plan": plan,
        "kavsak_verisi": {
            "ad": kavsak_verisi.get("ad"),
            "durum": kavsak_verisi.get("durum")
        }
    }

@app.get("/kavsak/{kavsak_kodu}")
def get_intersection(kavsak_kodu: str):
    """Kavşak bilgilerini getir"""
    veri = get_intersection_from_db(kavsak_kodu)
    if not veri:
        raise HTTPException(status_code=404, detail="Kavşak bulunamadı")
    return veri

@app.get("/kavsak/{kavsak_kodu}/gecmis")
def get_intersection_history(kavsak_kodu: str, limit: int = 50):
    """Kavşak geçmişini getir"""
    try:
        # UUID'yi bul
        kavsak = get_intersection_from_db(kavsak_kodu)
        if not kavsak:
            raise HTTPException(status_code=404, detail="Kavşak bulunamadı")
        
        kavsak_uuid = kavsak["id"]
        
        # Son planları getir
        planlar = supabase.table("sinyal_planlari").select("*").eq(
            "kavsak_id", kavsak_uuid
        ).order("uygulama_tarihi", desc=True).limit(limit).execute()
        
        # Son sensör loglarını getir
        sensorler = supabase.table("sensor_kayitlari").select("*").eq(
            "kavsak_id", kavsak_uuid
        ).order("kayit_tarihi", desc=True).limit(limit).execute()
        
        # Son olayları getir
        olaylar = supabase.table("sistem_olaylari").select("*").eq(
            "kavsak_id", kavsak_uuid
        ).order("olusturulma_tarihi", desc=True).limit(20).execute()
        
        return {
            "kavsak": kavsak,
            "sinyal_planlari": planlar.data,
            "sensor_kayitlari": sensorler.data,
            "sistem_olaylari": olaylar.data
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/kavsaklar")
def get_all_intersections():
    """Tüm kavşakları listele"""
    try:
        response = supabase.table("kavsaklar").select(
            "id, kavsak_kodu, ad, enlem, boylam, durum, calisma_modu, ilce, mahalle"
        ).execute()
        return {"kavsaklar": response.data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/saglik")
def health_check():
    """Sistem sağlık kontrolü"""
    try:
        # DB bağlantısını test et
        supabase.table("kavsaklar").select("count").limit(1).execute()
        db_durum = "ok"
    except:
        db_durum = "error"
    
    # Maestro bağlantısını test et
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        sock.connect((MAESTRO_HOST, MAESTRO_PORT))
        sock.close()
        maestro_durum = "ok"
    except:
        maestro_durum = "error"
    
    return {
        "durum": "calisiyor",
        "veritabani": db_durum,
        "maestro": maestro_durum,
        "zaman_damgasi": datetime.utcnow().isoformat()
    }

if __name__ == "__main__":
    print(f"[MERKEZI KONTROL] 7000 portunda başlatılıyor")
    print(f"[MERKEZI KONTROL] Supabase URL: {SUPABASE_URL}")
    uvicorn.run("central_control:app", host="0.0.0.0", port=7000, reload=True)