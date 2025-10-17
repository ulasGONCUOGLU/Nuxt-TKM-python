// types/index.ts

// Kavşak türü
export interface Kavsak {
  id: string;
  kavsak_kodu: string;
  ad: string;
  enlem: number;
  boylam: number;
  durum: string;
  calisma_modu: string;
  ilce: string;
  mahalle: string;
  cevrim_suresi: number;
  kayip_sure: number;
  kavsak_fazlari?: Faz[];
}

// Faz türü
export interface Faz {
  id: string;
  faz_kodu: string;
  faz_adi: string;
  faz_sirasi: number;
  min_yesil: number;
  max_yesil: number;
  sari_sure: number;
  tum_kirmizi_sure: number;
  faz_tipi: string;
  korumali_faz: boolean;
  halka_detektorler: string[];
  rfid_var: boolean;
  video_algilama_var: boolean;
}

// Sinyal planı türü
export interface SinyalPlani {
  kavsak_kodu: string;
  zaman_damgasi: number;
  cycle: number;
  lost_time: number;
  phases: Record<string, number>;
  mode: string;
}

// Sensör verisi türü
export interface SensorVerisi {
  intersection_id: string;
  loops: {
    l1: number;
    l2: number;
  };
  rfid: number;
  queue_length: number;
}

// Sistem sağlık türü
export interface SistemSaglik {
  durum: string;
  veritabani: string;
  maestro: string;
  zaman_damgasi: string;
}

export interface YeniKavsakForm {
  kavsak_kodu: string;
  // ad: string;
  ilce: string;
  mahalle: string;
  adres: string;
  enlem: number;
  boylam: number;
  cevrim_suresi: number;
  kayip_sure: number;
  durum: 'aktif' | 'pasif' | 'bakim' | 'ariza';
  calisma_modu: 'sabit' | 'uyarlamali' | 'manuel' | 'cevrimdisi';
  fazlar: Faz[];
}