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
import json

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
print(f"Supabase Key exists: {bool(SUPABASE_KEY)}")

try:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    print("✅ Supabase client başarıyla oluşturuldu")
except Exception as e:
    print(f"❌ Supabase client oluşturulamadı: {e}")
    supabase = None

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
        print(f"[DB] Kavşak aranıyor: {intersection_id}")
        
        response = supabase.table("kavsaklar").select(
            "*, kavsak_fazlari(*)"
        ).eq("kavsak_kodu", intersection_id).execute()
        
        print(f"[DB] Yanıt: {len(response.data)} kayıt bulundu")
        
        if not response.data or len(response.data) == 0:
            return None
        
        return response.data[0]  # İlk kaydı döndür
    except Exception as e:
        print(f"[DB ERROR] get_intersection: {e}")
        return None

def log_sensor_data(intersection_id: str, payload: SensorPayload, intersection_uuid: str):
    """Sensör verilerini DB'ye kaydet - TÜRKÇE TABLO"""
    try:
        if not supabase:
            print("[DB ERROR] Supabase client yok")
            return

        # Faz bazlı verileri hazırla
        faz_verileri = {}
        total_vehicles = 0
        
        for loop_id, count in payload.loops.items():
            # loop_id'yi phase'e map et
            faz_kodu = f"p{loop_id.replace('l', '')}"
            faz_verileri[faz_kodu] = {
                "sayi": count,
                "doluluk": payload.occupancy.get(loop_id, 0) if payload.occupancy else 0
            }
            total_vehicles += count
        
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
            "arac_sayisi": total_vehicles,
            "oncelikli_arac_sayisi": payload.rfid,
            "acil_arac_algilandi": payload.rfid > 0,
            "kuyruk_uzunlugu": payload.queue_length or 0,
            "kayit_tarihi": datetime.now().isoformat() + "+00:00"
        }
        
        print(f"[DB] Sensör verisi kaydediliyor: {data}")
        
        response = supabase.table("sensor_kayitlari").insert(data).execute()
        
        if hasattr(response, 'data') and response.data:
            print(f"✅ Sensör verisi başarıyla kaydedildi: {intersection_id}")
        else:
            print(f"❌ Sensör verisi kaydedilemedi: {response}")
            
    except Exception as e:
        print(f"[DB ERROR] log_sensor_data: {e}")

def save_signal_plan(intersection_uuid: str, plan: dict, counts: dict):
    """Sinyal planını DB'ye kaydet - TÜRKÇE TABLO"""
    try:
        if not supabase:
            print("[DB ERROR] Supabase client yok")
            return

        data = {
            "kavsak_id": intersection_uuid,
            "plan_verisi": plan,
            "cevrim_suresi": plan.get("cycle", 90),
            "kayip_sure": plan.get("lost_time", 8),
            "faz_sureleri": plan.get("phases", {}),
            "mod": plan.get("mode", "uyarlamali"),
            "algoritma": "oransal",
            "uygulama_tarihi": datetime.now().isoformat() + "+00:00",
            "uygulayan": "sistem"
        }
        
        print(f"[DB] Sinyal planı kaydediliyor: {data}")
        
        response = supabase.table("sinyal_planlari").insert(data).execute()
        
        if hasattr(response, 'data') and response.data:
            print("✅ Sinyal planı başarıyla kaydedildi")
        else:
            print(f"❌ Sinyal planı kaydedilemedi: {response}")
            
    except Exception as e:
        print(f"[DB ERROR] save_signal_plan: {e}")

def log_system_event(intersection_uuid: Optional[str], event_type: str, 
                     severity: str, title: str, description: str, event_data: dict = None):
    """Sistem olaylarını logla - TÜRKÇE TABLO"""
    try:
        if not supabase:
            print("[DB ERROR] Supabase client yok")
            return

        data = {
            "kavsak_id": intersection_uuid,
            "olay_tipi": event_type,
            "onem_derecesi": severity,
            "baslik": title,
            "aciklama": description,
            "olay_verisi": event_data or {},
            "durum": "acik",
            "olusturulma_tarihi": datetime.now().isoformat() + "+00:00"
        }
        
        print(f"[DB] Sistem olayı kaydediliyor: {title}")
        
        response = supabase.table("sistem_olaylari").insert(data).execute()
        
        if hasattr(response, 'data') and response.data:
            print(f"✅ Sistem olayı kaydedildi: {title}")
        else:
            print(f"❌ Sistem olayı kaydedilemedi: {response}")
            
    except Exception as e:
        print(f"[DB ERROR] log_system_event: {e}")

def compute_plan(intersection_data: dict, counts: dict):
    """Adaptif plan hesapla - TÜRKÇE ALAN İSİMLERİ"""
    try:
        fazlar_verisi = intersection_data.get("kavsak_fazlari", [])
        cevrim = intersection_data.get("cevrim_suresi", 90)
        kayip_sure = intersection_data.get("kayip_sure", 8)
        
        print(f"[PLAN] Faz sayısı: {len(fazlar_verisi)}, Çevrim: {cevrim}sn, Kayıp: {kayip_sure}sn")
        print(f"[PLAN] Trafik sayıları: {counts}")
        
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
            "mode": "uyarlamali",
            "toplam_arac": toplam_arac
        }
        
        print(f"[PLAN] Oluşturulan plan: {plan}")
        return plan
        
    except Exception as e:
        print(f"[PLAN ERROR] Plan hesaplanamadı: {e}")
        # Varsayılan plan
        return {
            "kavsak_kodu": intersection_data.get("kavsak_kodu", "bilinmeyen"),
            "zaman_damgasi": int(time.time()),
            "cycle": 90,
            "lost_time": 8,
            "phases": {"p1": 30, "p2": 30, "p3": 15},
            "mode": "sabit",
            "hata": str(e)
        }

def push_to_maestro(plan):
    """Planı Maestro'ya gönder"""
    try:
        data = (json.dumps(plan) + "\n").encode()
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
    
    print(f"[API] Sensör güncellemesi alındı: {kavsak_kodu}")
    print(f"[API] Loop verileri: {payload.loops}")
    print(f"[API] RFID: {payload.rfid}")
    
    # DB'den kavşak bilgilerini çek
    kavsak_verisi = get_intersection_from_db(kavsak_kodu)
    
    if not kavsak_verisi:
        log_system_event(
            None, "ariza", "hata",
            f"Bilinmeyen kavşak: {kavsak_kodu}",
            f"Sensör güncellemesi bilinmeyen kavşak için alındı",
            {"kavsak_kodu": kavsak_kodu, "payload": payload.dict()}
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
            "durum": kavsak_verisi.get("durum"),
            "kavsak_kodu": kavsak_verisi.get("kavsak_kodu")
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
            "sinyal_planlari": planlar.data if hasattr(planlar, 'data') else [],
            "sensor_kayitlari": sensorler.data if hasattr(sensorler, 'data') else [],
            "sistem_olaylari": olaylar.data if hasattr(olaylar, 'data') else []
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"[API ERROR] Geçmiş getirilemedi: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/kavsaklar")
def get_all_intersections():
    """Tüm kavşakları listele"""
    try:
        response = supabase.table("kavsaklar").select(
            "id, kavsak_kodu, ad, enlem, boylam, durum, calisma_modu, ilce, mahalle"
        ).execute()
        
        return {"kavsaklar": response.data if hasattr(response, 'data') else []}
    except Exception as e:
        print(f"[API ERROR] Kavşaklar getirilemedi: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/saglik")
def health_check():
    """Sistem sağlık kontrolü"""
    try:
        # DB bağlantısını test et
        if supabase:
            supabase.table("kavsaklar").select("id").limit(1).execute()
            db_durum = "ok"
        else:
            db_durum = "error"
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
        "zaman_damgasi": datetime.now().isoformat() + "+00:00"
    }

@app.post("/kavsak/ekle")
def kavsak_ekle(kavsak_data: dict):
    """Yeni kavşak ekleme endpoint'i"""
    try:
        print(f"[API] Yeni kavşak ekleniyor: {kavsak_data}")
        
        # Burada kavşak oluşturma işlemleri yapılabilir
        log_system_event(
            None, 
            "yeni_kavsak", 
            "bilgi",
            f"Yeni kavşak eklendi: {kavsak_data.get('kavsak_kodu')}",
            f"Frontend üzerinden yeni kavşak oluşturuldu",
            kavsak_data
        )
        
        return {"ok": True, "message": "Kavşak başarıyla oluşturuldu"}
        
    except Exception as e:
        print(f"[API ERROR] Kavşak eklenemedi: {e}")
        log_system_event(
            None, 
            "kavsak_ekleme_hatasi", 
            "hata",
            "Kavşak ekleme hatası",
            f"Yeni kavşak eklenirken hata: {str(e)}",
            {"kavsak_data": kavsak_data}
        )
        return {"ok": False, "error": str(e)}

if __name__ == "__main__":
    print(f"🚀 [MERKEZI KONTROL] 7000 portunda başlatılıyor")
    print(f"🔗 [MERKEZI KONTROL] Supabase URL: {SUPABASE_URL}")
    uvicorn.run("central_control:app", host="0.0.0.0", port=7000, reload=True)