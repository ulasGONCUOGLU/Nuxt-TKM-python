<!-- components/KavsakGecmisi.vue -->
<template>
  <div class="kavsak-gecmisi">
    <div class="gecmis-baslik">
      <h4>Son 10 Kayıt</h4>
      <button 
        @click="verileriYenile" 
        class="yenile-btn"
        :disabled="yukleniyor"
      >
        {{ yukleniyor ? '...' : '🔄' }}
      </button>
    </div>

    <div v-if="yukleniyor" class="yukleniyor">
      <div class="loading-spinner"></div>
      <span>Veriler yükleniyor...</span>
    </div>

    <div v-else-if="gecmisVerisi && gecmisVerisi.length > 0" class="gecmis-listesi">
      <div 
        v-for="kayit in gecmisVerisi" 
        :key="kayit.id" 
        class="kayit-item"
      >
        <div class="kayit-zaman">
          {{ formatTarih(kayit.uygulama_tarihi || kayit.olusturulma_tarihi) }}
        </div>
        
        <div class="kayit-detay">
          <div class="kayit-tip" :class="kayitTipi(kayit)">
            {{ kayitTipiText(kayit) }}
          </div>
          
          <div v-if="kayit.faz_sureleri" class="faz-ozet">
            <span 
              v-for="(sure, faz) in kayit.faz_sureleri" 
              :key="faz"
              class="faz-badge"
            >
              {{ faz }}: {{ sure }}sn
            </span>
          </div>
          
          <div v-if="kayit.arac_sayisi !== undefined" class="sensor-ozet">
            <span>🚗 {{ kayit.arac_sayisi }} araç</span>
            <span v-if="kayit.oncelikli_arac_sayisi > 0" class="oncelikli">
              🔥 {{ kayit.oncelikli_arac_sayisi }} öncelikli
            </span>
          </div>

          <div class="kayit-meta">
            <span class="mod">{{ kayit.mod || kayit.veri_kalitesi || 'sistem' }}</span>
            <span v-if="kayit.uygulayan" class="uygulayan">
              • {{ kayit.uygulayan }}
            </span>
          </div>
        </div>
      </div>
    </div>

    <div v-else class="bos-liste">
      <div class="bos-ikon">📊</div>
      <p>Henüz geçmiş veri bulunmuyor</p>
      <small>İlk sensör verinizi göndererek başlayın</small>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { SinyalPlani } from '~/types';

const props = defineProps<{
  kavsakKodu: string;
}>();

const supabase = useSupabaseClient();
const yukleniyor = ref(false);
const gecmisVerisi = ref<any[]>([]);

// Kayıt tipini belirle
const kayitTipi = (kayit: any) => {
  if (kayit.faz_sureleri) return 'plan';
  if (kayit.arac_sayisi !== undefined) return 'sensor';
  return 'olay';
};

const kayitTipiText = (kayit: any) => {
  const tip = kayitTipi(kayit);
  switch (tip) {
    case 'plan': return '📋 Sinyal Planı';
    case 'sensor': return '📡 Sensör Verisi';
    default: return '📝 Sistem Olayı';
  }
};

const formatTarih = (tarih: string) => {
  if (!tarih) return 'Bilinmeyen';
  const date = new Date(tarih);
  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const diffMins = Math.floor(diffMs / 60000);
  const diffHours = Math.floor(diffMs / 3600000);
  
  if (diffMins < 1) return 'Şimdi';
  if (diffMins < 60) return `${diffMins} dk önce`;
  if (diffHours < 24) return `${diffHours} sa önce`;
  
  return date.toLocaleDateString('tr-TR', {
    day: '2-digit',
    month: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  });
};

const gecmisVerileriniGetir = async () => {
  yukleniyor.value = true;
  try {
    // Önce kavşak ID'sini bul
    const { data: kavsakData, error: kavsakError } = await supabase
      .from('kavsaklar')
      .select('id')
      .eq('kavsak_kodu', props.kavsakKodu)
      .single();

    if (kavsakError) throw kavsakError;

    const kavsakId = kavsakData.id;

    // Sinyal planlarını getir
    const { data: planlar, error: planError } = await supabase
      .from('sinyal_planlari')
      .select('*')
      .eq('kavsak_id', kavsakId)
      .order('uygulama_tarihi', { ascending: false })
      .limit(5);

    if (planError) throw planError;

    // Sensör kayıtlarını getir
    const { data: sensorler, error: sensorError } = await supabase
      .from('sensor_kayitlari')
      .select('*')
      .eq('kavsak_id', kavsakId)
      .order('kayit_tarihi', { ascending: false })
      .limit(5);

    if (sensorError) throw sensorError;

    // Verileri birleştir ve sırala
    const tumVeriler = [
      ...(planlar || []).map((p: any) => ({ ...p, tip: 'plan' })),
      ...(sensorler || []).map((s: any) => ({ ...s, tip: 'sensor' }))
    ].sort((a, b) => {
      const tarihA = new Date(a.uygulama_tarihi || a.kayit_tarihi || a.olusturulma_tarihi);
      const tarihB = new Date(b.uygulama_tarihi || b.kayit_tarihi || b.olusturulma_tarihi);
      return tarihB.getTime() - tarihA.getTime();
    }).slice(0, 10);

    gecmisVerisi.value = tumVeriler;

  } catch (error: any) {
    console.error('Geçmiş veriler yüklenirken hata:', error);
    gecmisVerisi.value = [];
  } finally {
    yukleniyor.value = false;
  }
};

const verileriYenile = () => {
  gecmisVerileriniGetir();
};

// İlk yükleme
onMounted(() => {
  gecmisVerileriniGetir();
});

// Kavşak kodu değiştiğinde verileri yenile
watch(() => props.kavsakKodu, () => {
  gecmisVerileriniGetir();
});
</script>

<style scoped>
.kavsak-gecmisi {
  max-height: 400px;
  overflow-y: auto;
}

.gecmis-baslik {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
  padding-bottom: 10px;
  border-bottom: 1px solid #e0e0e0;
}

.gecmis-baslik h4 {
  margin: 0;
  color: #2c3e50;
  font-size: 1.1em;
}

.yenile-btn {
  background: none;
  border: none;
  font-size: 1.2em;
  cursor: pointer;
  padding: 5px;
  border-radius: 4px;
  transition: background-color 0.2s;
}

.yenile-btn:hover:not(:disabled) {
  background: #e9ecef;
}

.yenile-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.yukleniyor {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 30px;
  color: #6c757d;
  gap: 10px;
}

.loading-spinner {
  width: 20px;
  height: 20px;
  border: 2px solid #e0e0e0;
  border-top: 2px solid #007bff;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.gecmis-listesi {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.kayit-item {
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  padding: 12px;
  background: white;
  transition: box-shadow 0.2s;
}

.kayit-item:hover {
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.kayit-zaman {
  font-size: 0.75em;
  color: #6c757d;
  margin-bottom: 8px;
}

.kayit-detay {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.kayit-tip {
  font-weight: 600;
  font-size: 0.9em;
  color: #495057;
}

.faz-ozet {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}

.faz-badge {
  background: #e7f3ff;
  color: #0066cc;
  padding: 2px 6px;
  border-radius: 12px;
  font-size: 0.75em;
  font-weight: 500;
}

.sensor-ozet {
  display: flex;
  gap: 10px;
  font-size: 0.85em;
}

.oncelikli {
  color: #dc3545;
  font-weight: 500;
}

.kayit-meta {
  font-size: 0.8em;
  color: #6c757d;
  display: flex;
  gap: 5px;
  align-items: center;
}

.mod {
  background: #f8f9fa;
  padding: 1px 6px;
  border-radius: 4px;
  font-size: 0.75em;
}

.uygulayan {
  font-style: italic;
}

.bos-liste {
  text-align: center;
  padding: 40px 20px;
  color: #6c757d;
}

.bos-ikon {
  font-size: 2.5em;
  margin-bottom: 10px;
  opacity: 0.5;
}

.bos-liste p {
  margin: 0 0 5px 0;
  font-weight: 500;
}

.bos-liste small {
  font-size: 0.85em;
}
</style>