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

load_dotenv()

app = Flask(__name__)
CORS(app)

# Supabase client
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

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
    
    gecen_sure = (datetime.utcnow() - durum["son_sensor_kaydi"]).total_seconds()
    return gecen_sure >= 30

@app.route("/sensor/update", methods=["POST"])
def sensor_update():
    """Sensör verilerini güncelle"""
    j = request.get_json()
    if not j:
        return jsonify({"hata": "json yok"}), 400
    
    donguler = j.get("loops", {})
    for k, v in donguler.items():
        durum["donguler"][k] = int(v)
    
    durum["rfid_tespit"] = durum["rfid_tespit"] + int(j.get("rfid", 0))
    durum["son_guncelleme"] = datetime.utcnow().isoformat() + "Z"
    
    return jsonify({"ok": True, "durum": durum})

@app.route("/plan_uygula", methods=["POST"])
def apply_plan():
    """Sinyal planını uygula ve DB'ye kaydet - TÜRKÇE TABLO"""
    plan = request.get_json()
    durum["mevcut_plan"] = plan
    
    # Çıkışları güncelle
    if plan and "phases" in plan:
        durum["cikislar"] = {
            p: ("G" if plan["phases"].get(p, 0) > 0 else "R") 
            for p in plan["phases"]
        }
    
    # Plan süreleri DB'ye kaydet
    try:
        # Kavşak UUID'sini bul
        kavsak = supabase.table("kavsaklar").select("id").eq(
            "kavsak_kodu", durum["kavsak_kodu"]
        ).single().execute()
        
        if kavsak.data:
            kavsak_uuid = kavsak.data["id"]
            
            # Planı kaydet
            veri = {
                "kavsak_id": kavsak_uuid,
                "plan_verisi": plan,
                "cevrim_suresi": plan.get("cycle", 90),
                "kayip_sure": plan.get("lost_time", 8),
                "faz_sureleri": plan.get("phases", {}),
                "mod": "kenar_uygulamali",
                "algoritma": "merkezden",
                "uygulayan": "kenar_emulator"
            }
            
            supabase.table("sinyal_planlari").insert(veri).execute()
            print(f"[KENAR DB] Plan veritabanına kaydedildi")
    except Exception as e:
        print(f"[KENAR DB HATASI] plan_uygula: {e}")
    
    return jsonify({"uygulandi": True, "plan": plan})

@app.route("/durum", methods=["GET"])
def status():
    """Edge durumunu getir"""
    return jsonify(durum)

@app.route("/sifirla", methods=["POST"])
def reset():
    """Sensör değerlerini sıfırla"""
    durum["donguler"] = {"l1": 0, "l2": 0}
    durum["rfid_tespit"] = 0
    return jsonify({"ok": True, "durum": durum})

# Background thread: 30 saniyede bir sensör verilerini logla
def sensor_kaydedici():
    """Her 30 saniyede bir sensör verilerini DB'ye logla - TÜRKÇE TABLO"""
    while True:
        try:
            time.sleep(30)
            
            if durum["donguler"]["l1"] == 0 and durum["donguler"]["l2"] == 0 and durum["rfid_tespit"] == 0:
                continue
            
            # Kavşak UUID'sini bul
            kavsak = supabase.table("kavsaklar").select("id").eq(
                "kavsak_kodu", durum["kavsak_kodu"]
            ).single().execute()
            
            if not kavsak.data:
                continue
            
            kavsak_uuid = kavsak.data["id"]
            
            # Faz verileri hazırla
            faz_verileri = {
                "p1": {"sayi": durum["donguler"]["l1"], "doluluk": 0},
                "p2": {"sayi": durum["donguler"]["l2"], "doluluk": 0},
                "p3": {"sayi": durum["rfid_tespit"], "oncelikli_arac": durum["rfid_tespit"] > 0}
            }
            
            veri = {
                "kavsak_id": kavsak_uuid,
                "detektor_kodu": "kenar_sistem",
                "faz_verileri": faz_verileri,
                "arac_sayisi": durum["donguler"]["l1"] + durum["donguler"]["l2"],
                "oncelikli_arac_sayisi": durum["rfid_tespit"],
                "acil_arac_algilandi": durum["rfid_tespit"] > 0,
                "veri_kalitesi": "iyi"
            }
            
            supabase.table("sensor_kayitlari").insert(veri).execute()
            durum["son_sensor_kaydi"] = datetime.utcnow()
            print(f"[KENAR DB] Sensör verisi kaydedildi (30s aralık)")
            
        except Exception as e:
            print(f"[KENAR DB HATASI] sensor_kaydedici: {e}")

# Background thread'i başlat
kaydedici_thread = threading.Thread(target=sensor_kaydedici, daemon=True)
kaydedici_thread.start()

if __name__ == "__main__":
    print(f"[KENAR EMULATOR] 6000 portunda başlatılıyor")
    print(f"[KENAR EMULATOR] Supabase URL: {SUPABASE_URL}")
    app.run(host="0.0.0.0", port=6000, debug=True)