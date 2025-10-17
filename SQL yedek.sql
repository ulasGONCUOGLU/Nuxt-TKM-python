-- ============================================
-- TRAFİK SİNYALİZASYON SİSTEMİ - SUPABASE SQL
-- ============================================

-- 1. KAVŞAKLAR TABLOSU (kavsaklar)
-- ============================================
CREATE TABLE IF NOT EXISTS kavsaklar (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  kavsak_kodu VARCHAR(50) UNIQUE NOT NULL, -- DNZ-Cinar-01 gibi
  ad VARCHAR(255) NOT NULL,
  
  -- Konum bilgileri
  enlem DECIMAL(10, 7) NOT NULL,
  boylam DECIMAL(10, 7) NOT NULL,
  adres TEXT,
  ilce VARCHAR(100),
  mahalle VARCHAR(100) DEFAULT 'Denizli',
  
  -- Teknik parametreler
  cevrim_suresi INTEGER NOT NULL DEFAULT 90, -- saniye
  kayip_sure INTEGER NOT NULL DEFAULT 8, -- saniye
  ofset_suresi INTEGER DEFAULT 0, -- koordinasyon için offset
  
  -- Çevrimdışı koruma modu ayarları
  cevrimdisi_mod_aktif BOOLEAN DEFAULT true,
  cevrimdisi_cevrim_suresi INTEGER DEFAULT 90,
  cevrimdisi_fazlar JSONB, -- [{faz: "p1", yesil: 30, sari: 3, kirmizi: 57}, ...]
  
  -- Donanım bilgileri
  kontrolcu_tipi VARCHAR(100), -- Maestro, Siemens vb.
  kontrolcu_versiyon VARCHAR(50),
  kontrolcu_ip VARCHAR(45),
  kontrolcu_port INTEGER DEFAULT 5000,
  iletisim_protokolu VARCHAR(50) DEFAULT 'TCP',
  
  -- Durum bilgileri
  durum VARCHAR(20) DEFAULT 'aktif', -- aktif, pasif, bakim, ariza
  calisma_modu VARCHAR(20) DEFAULT 'uyarlamali', -- sabit, uyarlamali, manuel, cevrimdisi
  
  -- Meta bilgiler
  kurulum_tarihi TIMESTAMP WITH TIME ZONE,
  son_bakim TIMESTAMP WITH TIME ZONE,
  notlar TEXT,
  
  olusturulma_tarihi TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  guncelleme_tarihi TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Index'ler
CREATE INDEX idx_kavsaklar_durum ON kavsaklar(durum);
CREATE INDEX idx_kavsaklar_mahalle_ilce ON kavsaklar(mahalle, ilce);
CREATE INDEX idx_kavsaklar_konum ON kavsaklar(enlem, boylam);

-- ============================================
-- 2. FAZ TANIMLARI (kavsak_fazlari)
-- ============================================
CREATE TABLE IF NOT EXISTS kavsak_fazlari (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  kavsak_id UUID REFERENCES kavsaklar(id) ON DELETE CASCADE,
  
  faz_kodu VARCHAR(20) NOT NULL, -- p1, p2, p3, p4...
  faz_adi VARCHAR(100), -- Kuzey-Güney, Doğu-Batı vb.
  faz_sirasi INTEGER NOT NULL, -- Sıralama
  
  -- Süre limitleri
  min_yesil INTEGER NOT NULL DEFAULT 8, -- minimum yeşil süresi
  max_yesil INTEGER NOT NULL DEFAULT 50, -- maximum yeşil süresi
  sari_sure INTEGER DEFAULT 3, -- sarı süre
  tum_kirmizi_sure INTEGER DEFAULT 2, -- tüm kırmızı süre
  
  -- Faz tipleri
  faz_tipi VARCHAR(20) DEFAULT 'arac', -- arac, yaya, acil
  korumali_faz BOOLEAN DEFAULT false, -- korumalı faz mı
  
  -- Detektör bağlantıları
  halka_detektorler VARCHAR(255)[], -- [l1, l2] gibi
  rfid_var BOOLEAN DEFAULT false,
  video_algilama_var BOOLEAN DEFAULT false,
  
  olusturulma_tarihi TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  
  UNIQUE(kavsak_id, faz_kodu)
);

CREATE INDEX idx_fazlar_kavsak ON kavsak_fazlari(kavsak_id);

-- ============================================
-- 3. FAZ ÇAKIŞMA MATRİSİ (faz_cakismalari)
-- ============================================
CREATE TABLE IF NOT EXISTS faz_cakismalari (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  kavsak_id UUID REFERENCES kavsaklar(id) ON DELETE CASCADE,
  
  faz_1 VARCHAR(20) NOT NULL,
  faz_2 VARCHAR(20) NOT NULL,
  
  ust_uste_calabilir BOOLEAN DEFAULT false, -- aynı anda yeşil olabilir mi
  cakis_tipi VARCHAR(20) DEFAULT 'sert', -- sert, yumusak
  
  olusturulma_tarihi TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  
  UNIQUE(kavsak_id, faz_1, faz_2)
);

CREATE INDEX idx_cakismalar_kavsak ON faz_cakismalari(kavsak_id);

-- ============================================
-- 4. ALGILAMA BÖLGELERİ (algilama_bolgeleri)
-- ============================================
CREATE TABLE IF NOT EXISTS algilama_bolgeleri (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  kavsak_id UUID REFERENCES kavsaklar(id) ON DELETE CASCADE,
  
  detektor_kodu VARCHAR(50) NOT NULL, -- l1, l2, rfid1 vb.
  detektor_tipi VARCHAR(20) NOT NULL, -- halka, rfid, video, radar
  
  -- Bağlı olduğu faz
  faz_kodu VARCHAR(20),
  
  -- Konum/mesafe bilgisi
  dur_cizgisi_mesafesi INTEGER, -- metre cinsinden
  serit_numarasi INTEGER,
  yon VARCHAR(50), -- kuzey, guney, dogu, bati
  
  -- Teknik bilgiler
  ip_adresi VARCHAR(45),
  durum VARCHAR(20) DEFAULT 'aktif',
  hassasiyet INTEGER DEFAULT 50, -- 0-100
  
  son_kalibrasyon TIMESTAMP WITH TIME ZONE,
  notlar TEXT,
  
  olusturulma_tarihi TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  guncelleme_tarihi TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  
  UNIQUE(kavsak_id, detektor_kodu)
);

CREATE INDEX idx_detektorler_kavsak ON algilama_bolgeleri(kavsak_id);
CREATE INDEX idx_detektorler_durum ON algilama_bolgeleri(durum);

-- ============================================
-- 5. KORİDORLAR (koridorlar)
-- ============================================
CREATE TABLE IF NOT EXISTS koridorlar (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  
  koridor_kodu VARCHAR(50) UNIQUE NOT NULL, -- COR-001
  ad VARCHAR(255) NOT NULL,
  aciklama TEXT,
  
  -- Koridor özellikleri
  toplam_uzunluk INTEGER, -- metre
  yon VARCHAR(50), -- kuzey-guney, dogu-bati, cift-yon
  ortalama_hiz INTEGER DEFAULT 50, -- km/h
  
  -- Koordinasyon ayarları
  koordinasyon_aktif BOOLEAN DEFAULT true,
  ana_kavsak_id UUID REFERENCES kavsaklar(id),
  cevrim_suresi INTEGER DEFAULT 90,
  
  durum VARCHAR(20) DEFAULT 'aktif',
  
  olusturulma_tarihi TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  guncelleme_tarihi TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_koridorlar_durum ON koridorlar(durum);

-- ============================================
-- 6. KORİDOR-KAVŞAK İLİŞKİSİ (koridor_kavsak_iliskileri)
-- ============================================
CREATE TABLE IF NOT EXISTS koridor_kavsak_iliskileri (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  
  koridor_id UUID REFERENCES koridorlar(id) ON DELETE CASCADE,
  kavsak_id UUID REFERENCES kavsaklar(id) ON DELETE CASCADE,
  
  sira_numarasi INTEGER NOT NULL, -- koridordaki sırası
  onceki_mesafe INTEGER, -- önceki kavşaktan mesafe (metre)
  seyahat_suresi INTEGER, -- önceki kavşaktan seyahat süresi (saniye)
  ofset_suresi INTEGER DEFAULT 0, -- bu kavşağa özel offset
  
  ana_kavsak BOOLEAN DEFAULT false, -- ana kavşak mı
  
  olusturulma_tarihi TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  
  UNIQUE(koridor_id, kavsak_id)
);

CREATE INDEX idx_koridor_kavsak_koridor ON koridor_kavsak_iliskileri(koridor_id);
CREATE INDEX idx_koridor_kavsak_kavsak ON koridor_kavsak_iliskileri(kavsak_id);

-- ============================================
-- 7. SİNYAL PLANLARI (sinyal_planlari) - GEÇMİŞ
-- ============================================
CREATE TABLE IF NOT EXISTS sinyal_planlari (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  
  kavsak_id UUID REFERENCES kavsaklar(id) ON DELETE CASCADE,
  
  -- Plan detayları
  plan_verisi JSONB NOT NULL, -- tüm plan objesi
  cevrim_suresi INTEGER NOT NULL,
  kayip_sure INTEGER,
  
  -- Faz süreleri
  faz_sureleri JSONB NOT NULL, -- {p1: 30, p2: 25, p3: 15}
  
  -- Plan kaynağı
  mod VARCHAR(20), -- uyarlamali, sabit, manuel, acil
  algoritma VARCHAR(50), -- webster, oransal, ml_modeli vb.
  
  -- Uygulama durumu
  uygulama_tarihi TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  uygulayan VARCHAR(100), -- sistem, operator_id
  
  -- Performans metrikleri (sonradan güncellenebilir)
  ortalama_gecikme DECIMAL(10, 2),
  ortalama_kuyruk_uzunlugu DECIMAL(10, 2),
  akip_degeri INTEGER,
  
  olusturulma_tarihi TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_sinyal_planlari_kavsak ON sinyal_planlari(kavsak_id);
CREATE INDEX idx_sinyal_planlari_uygulama_tarihi ON sinyal_planlari(uygulama_tarihi);
CREATE INDEX idx_sinyal_planlari_mod ON sinyal_planlari(mod);

-- ============================================
-- 8. SENSÖR KAYITLARI (sensor_kayitlari) - GEÇMİŞ
-- ============================================
CREATE TABLE IF NOT EXISTS sensor_kayitlari (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  
  kavsak_id UUID REFERENCES kavsaklar(id) ON DELETE CASCADE,
  detektor_kodu VARCHAR(50),
  
  -- Sensör verileri
  arac_sayisi INTEGER DEFAULT 0,
  doluluk_orani DECIMAL(5, 2), -- yüzde
  hiz DECIMAL(5, 2), -- km/h
  kuyruk_uzunlugu INTEGER,
  
  -- Faz bazlı veriler
  faz_verileri JSONB, -- {p1: {sayi: 5, doluluk: 20}, p2: {...}}
  
  -- RFID/Özel araç
  oncelikli_arac_sayisi INTEGER DEFAULT 0,
  acil_arac_algilandi BOOLEAN DEFAULT false,
  
  -- Zaman
  kayit_tarihi TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  
  -- Veri kalitesi
  veri_kalitesi VARCHAR(20) DEFAULT 'iyi' -- iyi, kotu, tahmini
);

CREATE INDEX idx_sensor_kayitlari_kavsak ON sensor_kayitlari(kavsak_id);
CREATE INDEX idx_sensor_kayitlari_zaman ON sensor_kayitlari(kayit_tarihi);
CREATE INDEX idx_sensor_kayitlari_detektor ON sensor_kayitlari(detektor_kodu);

-- ============================================
-- 9. SİSTEM OLAYLARI (sistem_olaylari)
-- ============================================
CREATE TABLE IF NOT EXISTS sistem_olaylari (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  
  kavsak_id UUID REFERENCES kavsaklar(id) ON DELETE SET NULL,
  
  olay_tipi VARCHAR(50) NOT NULL, -- ariza, bakim, yapilandirma_degisikligi, baglanti_kesildi
  onem_derecesi VARCHAR(20) DEFAULT 'bilgi', -- bilgi, uyari, hata, kritik
  
  baslik VARCHAR(255) NOT NULL,
  aciklama TEXT,
  
  -- Olay detayları
  olay_verisi JSONB, -- ek bilgiler
  
  -- Durum takibi
  durum VARCHAR(20) DEFAULT 'acik', -- acik, farkinda, cozuldu, kapali
  farkinda_olan VARCHAR(100),
  farkinda_olma_tarihi TIMESTAMP WITH TIME ZONE,
  cozulme_tarihi TIMESTAMP WITH TIME ZONE,
  
  -- Bildirim
  bildirim_gonderildi BOOLEAN DEFAULT false,
  bilgilendirilen_kullanicilar TEXT[],
  
  olusturulma_tarihi TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  guncelleme_tarihi TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_olaylar_kavsak ON sistem_olaylari(kavsak_id);
CREATE INDEX idx_olaylar_durum ON sistem_olaylari(durum);
CREATE INDEX idx_olaylar_onem ON sistem_olaylari(onem_derecesi);
CREATE INDEX idx_olaylar_olusturulma ON sistem_olaylari(olusturulma_tarihi);
CREATE INDEX idx_olaylar_tip ON sistem_olaylari(olay_tipi);

-- ============================================
-- 10. OTOMATİK GÜNCELLEME TETİKLEYİCİLERİ
-- ============================================

-- guncelleme_tarihi otomatik güncelleme fonksiyonu
CREATE OR REPLACE FUNCTION guncelleme_tarihi_guncelle()
RETURNS TRIGGER AS $$
BEGIN
  NEW.guncelleme_tarihi = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Tetikleyicileri ekle
CREATE TRIGGER kavsaklar_guncelleme_tarihi BEFORE UPDATE ON kavsaklar
  FOR EACH ROW EXECUTE FUNCTION guncelleme_tarihi_guncelle();

CREATE TRIGGER algilama_bolgeleri_guncelleme_tarihi BEFORE UPDATE ON algilama_bolgeleri
  FOR EACH ROW EXECUTE FUNCTION guncelleme_tarihi_guncelle();

CREATE TRIGGER koridorlar_guncelleme_tarihi BEFORE UPDATE ON koridorlar
  FOR EACH ROW EXECUTE FUNCTION guncelleme_tarihi_guncelle();

CREATE TRIGGER sistem_olaylari_guncelleme_tarihi BEFORE UPDATE ON sistem_olaylari
  FOR EACH ROW EXECUTE FUNCTION guncelleme_tarihi_guncelle();

-- ============================================
-- 11. ÖRNEK VERİ (TEST İÇİN)
-- ============================================

-- Örnek kavşak
INSERT INTO kavsaklar (
  kavsak_kodu, ad, enlem, boylam, 
  cevrim_suresi, kayip_sure, 
  kontrolcu_tipi, kontrolcu_ip, kontrolcu_port,
  cevrimdisi_fazlar,
  ilce, mahalle
) VALUES (
  'DNZ-Cinar-01',
  'Çınar Kavşağı',
  37.78443863267974, 
  29.09199562035098,
  90,
  8,
  'Maestro',
  '127.0.0.1',
  5000,
  '[
    {"faz": "p1", "yesil": 30, "sari": 3, "kirmizi": 57},
    {"faz": "p2", "yesil": 30, "sari": 3, "kirmizi": 57},
    {"faz": "p3", "yesil": 15, "sari": 3, "kirmizi": 57}
  ]'::jsonb,
  'Denizli Merkez',
  'Denizli'
) ON CONFLICT (kavsak_kodu) DO NOTHING;

-- Örnek fazlar
INSERT INTO kavsak_fazlari (kavsak_id, faz_kodu, faz_adi, faz_sirasi, min_yesil, max_yesil, halka_detektorler, rfid_var)
SELECT 
  id,
  'p1',
  'Kuzey-Güney',
  1,
  8,
  50,
  ARRAY['l1'],
  false
FROM kavsaklar WHERE kavsak_kodu = 'DNZ-Cinar-01'
ON CONFLICT (kavsak_id, faz_kodu) DO NOTHING;

INSERT INTO kavsak_fazlari (kavsak_id, faz_kodu, faz_adi, faz_sirasi, min_yesil, max_yesil, halka_detektorler, rfid_var)
SELECT 
  id,
  'p2',
  'Doğu-Batı',
  2,
  8,
  50,
  ARRAY['l2'],
  false
FROM kavsaklar WHERE kavsak_kodu = 'DNZ-Cinar-01'
ON CONFLICT (kavsak_id, faz_kodu) DO NOTHING;

INSERT INTO kavsak_fazlari (kavsak_id, faz_kodu, faz_adi, faz_sirasi, min_yesil, max_yesil, rfid_var)
SELECT 
  id,
  'p3',
  'Öncelikli Araç',
  3,
  5,
  20,
  true
FROM kavsaklar WHERE kavsak_kodu = 'DNZ-Cinar-01'
ON CONFLICT (kavsak_id, faz_kodu) DO NOTHING;

-- Örnek çakışmalar
INSERT INTO faz_cakismalari (kavsak_id, faz_1, faz_2, ust_uste_calabilir, cakis_tipi)
SELECT 
  id,
  'p1',
  'p2',
  false,
  'sert'
FROM kavsaklar WHERE kavsak_kodu = 'DNZ-Cinar-01'
ON CONFLICT (kavsak_id, faz_1, faz_2) DO NOTHING;

-- ============================================
-- 12. SATIR DÜZEYİ GÜVENLİK (RLS) - HAZIR OLSUN
-- ============================================

-- Şimdilik aktif etmiyoruz, kullanıcı sistemi eklenince açılacak
-- ALTER TABLE kavsaklar ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE sinyal_planlari ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE sistem_olaylari ENABLE ROW LEVEL SECURITY;

-- ============================================
-- TAMAMLANDI ✅
-- ============================================

-- Tabloları kontrol et:
SELECT 
  table_name,
  (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = t.table_name) as sutun_sayisi
FROM information_schema.tables t
WHERE table_schema = 'public'
  AND table_type = 'BASE TABLE'
ORDER BY table_name;