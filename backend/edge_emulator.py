# ============================================
# backend/edge_emulator.py - GÜNCELLENDİ
# ============================================
from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
from supabase import create_client, Client
from dotenv import load_dotenv
import os
import threading
import time
import random

load_dotenv()

app = Flask(__name__)
CORS(app)

# Supabase client
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
print(f"🔗 [EDGE] Supabase URL: {SUPABASE_URL}")
print(f"🔑 [EDGE] Supabase Key exists: {bool(SUPABASE_KEY)}")

try:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    print("✅ [EDGE] Supabase client başarıyla oluşturuldu")
except Exception as e:
    print(f"❌ [EDGE] Supabase client oluşturulamadı: {e}")
    supabase = None

durum = {
    "kavsak_kodu": "DNZ-Cinar-01",
    "donguler": {"l1": 0, "l2": 0},
    "rfid_tespit": 0,
    "mevcut_plan": None,
    "cikislar": {},
    "son_guncelleme": None,
    "son_sensor_kaydi": None
}

def sensor_kaydi_yapilmali_mi():
    """30 saniye geçti mi kontrol et"""
    if durum["son_sensor_kaydi"] is None:
        return True
    
    gecen_sure = (datetime.now() - durum["son_sensor_kaydi"]).total_seconds()
    return gecen_sure >= 30

@app.route("/sensor/update", methods=["POST"])
def sensor_update():
    """Sensör verilerini güncelle"""
    try:
        j = request.get_json()
        if not j:
            return jsonify({"hata": "json yok"}), 400
        
        print(f"[EDGE] Sensör güncellemesi alındı: {j}")
        
        donguler = j.get("loops", {})
        for k, v in donguler.items():
            durum["donguler"][k] = int(v)
        
        durum["rfid_tespit"] = durum["rfid_tespit"] + int(j.get("rfid", 0))
        durum["son_guncelleme"] = datetime.now().isoformat() + "+00:00"
        
        # Otomatik olarak sensör verilerini kaydet
        sensor_verisi_kaydet()
        
        return jsonify({"ok": True, "durum": durum})
    
    except Exception as e:
        print(f"[EDGE ERROR] Sensör güncelleme hatası: {e}")
        return jsonify({"hata": str(e)}), 500

def sensor_verisi_kaydet():
    """Sensör verilerini DB'ye kaydet"""
    try:
        if not supabase:
            print("[EDGE ERROR] Supabase client yok")
            return

        # Kavşak UUID'sini bul
        kavsak_response = supabase.table("kavsaklar").select("id").eq(
            "kavsak_kodu", durum["kavsak_kodu"]
        ).execute()
        
        if not kavsak_response.data:
            print(f"[EDGE ERROR] Kavşak bulunamadı: {durum['kavsak_kodu']}")
            return
        
        kavsak_uuid = kavsak_response.data[0]["id"]
        
        # Faz verileri hazırla
        faz_verileri = {
            "p1": {"sayi": durum["donguler"]["l1"], "doluluk": random.randint(10, 80)},
            "p2": {"sayi": durum["donguler"]["l2"], "doluluk": random.randint(10, 80)},
            "p3": {"sayi": durum["rfid_tespit"], "oncelikli_arac": durum["rfid_tespit"] > 0}
        }
        
        veri = {
            "kavsak_id": kavsak_uuid,
            "detektor_kodu": "edge_system",
            "faz_verileri": faz_verileri,
            "arac_sayisi": durum["donguler"]["l1"] + durum["donguler"]["l2"],
            "oncelikli_arac_sayisi": durum["rfid_tespit"],
            "acil_arac_algilandi": durum["rfid_tespit"] > 0,
            "kuyruk_uzunlugu": random.randint(0, 20),
            "veri_kalitesi": "iyi",
            "kayit_tarihi": datetime.now().isoformat() + "+00:00"
        }
        
        print(f"[EDGE DB] Sensör verisi kaydediliyor: {veri}")
        
        response = supabase.table("sensor_kayitlari").insert(veri).execute()
        
        if hasattr(response, 'data') and response.data:
            durum["son_sensor_kaydi"] = datetime.now()
            print(f"✅ [EDGE DB] Sensör verisi kaydedildi")
        else:
            print(f"❌ [EDGE DB] Sensör verisi kaydedilemedi: {response}")
            
    except Exception as e:
        print(f"[EDGE DB HATASI] sensor_verisi_kaydet: {e}")

@app.route("/plan_uygula", methods=["POST"])
def apply_plan():
    """Sinyal planını uygula ve DB'ye kaydet - TÜRKÇE TABLO"""
    try:
        plan = request.get_json()
        durum["mevcut_plan"] = plan
        
        print(f"[EDGE] Plan uygulanıyor: {plan}")
        
        # Çıkışları güncelle
        if plan and "phases" in plan:
            durum["cikislar"] = {
                p: ("G" if plan["phases"].get(p, 0) > 0 else "R") 
                for p in plan["phases"]
            }
        
        # Plan süreleri DB'ye kaydet
        if supabase:
            # Kavşak UUID'sini bul
            kavsak_response = supabase.table("kavsaklar").select("id").eq(
                "kavsak_kodu", durum["kavsak_kodu"]
            ).execute()
            
            if kavsak_response.data:
                kavsak_uuid = kavsak_response.data[0]["id"]
                
                # Planı kaydet
                veri = {
                    "kavsak_id": kavsak_uuid,
                    "plan_verisi": plan,
                    "cevrim_suresi": plan.get("cycle", 90),
                    "kayip_sure": plan.get("lost_time", 8),
                    "faz_sureleri": plan.get("phases", {}),
                    "mod": "kenar_uygulamali",
                    "algoritma": "merkezden",
                    "uygulayan": "edge_emulator",
                    "uygulama_tarihi": datetime.now().isoformat() + "+00:00"
                }
                
                response = supabase.table("sinyal_planlari").insert(veri).execute()
                if hasattr(response, 'data') and response.data:
                    print(f"✅ [EDGE DB] Plan veritabanına kaydedildi")
                else:
                    print(f"❌ [EDGE DB] Plan kaydedilemedi: {response}")
        
        return jsonify({"uygulandi": True, "plan": plan})
    
    except Exception as e:
        print(f"[EDGE ERROR] Plan uygulanamadı: {e}")
        return jsonify({"hata": str(e)}), 500

@app.route("/durum", methods=["GET"])
def status():
    """Edge durumunu getir"""
    return jsonify(durum)

@app.route("/sifirla", methods=["POST"])
def reset():
    """Sensör değerlerini sıfırla"""
    durum["donguler"] = {"l1": 0, "l2": 0}
    durum["rfid_tespit"] = 0
    durum["son_guncelleme"] = datetime.now().isoformat() + "+00:00"
    return jsonify({"ok": True, "durum": durum})

@app.route("/simulasyon/baslat", methods=["POST"])
def simulasyon_baslat():
    """Rastgele sensör verisi üret"""
    try:
        # Rastgele trafik verileri üret
        durum["donguler"]["l1"] = random.randint(0, 50)
        durum["donguler"]["l2"] = random.randint(0, 50)
        durum["rfid_tespit"] = random.randint(0, 3)
        durum["son_guncelleme"] = datetime.now().isoformat() + "+00:00"
        
        # Sensör verilerini kaydet
        sensor_verisi_kaydet()
        
        return jsonify({
            "ok": True, 
            "durum": durum,
            "mesaj": f"Simülasyon başlatıldı: l1={durum['donguler']['l1']}, l2={durum['donguler']['l2']}, rfid={durum['rfid_tespit']}"
        })
    
    except Exception as e:
        print(f"[EDGE ERROR] Simülasyon başlatılamadı: {e}")
        return jsonify({"hata": str(e)}), 500

# Background thread: 30 saniyede bir sensör verilerini logla
def sensor_kaydedici():
    """Her 30 saniyede bir sensör verilerini DB'ye logla - TÜRKÇE TABLO"""
    while True:
        try:
            time.sleep(30)
            
            if durum["donguler"]["l1"] == 0 and durum["donguler"]["l2"] == 0 and durum["rfid_tespit"] == 0:
                continue
            
            sensor_verisi_kaydet()
            
        except Exception as e:
            print(f"[EDGE DB HATASI] sensor_kaydedici: {e}")

# Background thread'i başlat
kaydedici_thread = threading.Thread(target=sensor_kaydedici, daemon=True)
kaydedici_thread.start()

if __name__ == "__main__":
    print(f"🚀 [EDGE EMULATOR] 6000 portunda başlatılıyor")
    print(f"🔗 [EDGE EMULATOR] Supabase URL: {SUPABASE_URL}")
    app.run(host="0.0.0.0", port=6000, debug=True)