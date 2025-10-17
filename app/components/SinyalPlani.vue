<!-- components/SinyalPlani.vue -->
<template>
  <div class="sinyal-plani">
    <div v-if="plan" class="plan-detay">
      <div class="plan-baslik">
        <h4>Çevrim Süresi: {{ plan.cycle }}sn</h4>
        <p>Mod: {{ plan.mode }}</p>
        <p>Kayıp Süre: {{ plan.lost_time }}sn</p>
      </div>
      
      <div class="faz-sureleri">
        <h5>Faz Süreleri:</h5>
        <div v-for="(sure, fazKodu) in plan.phases" :key="fazKodu" class="faz-item">
          <div class="faz-bilgi">
            <span class="faz-kodu">{{ fazKodu.toUpperCase() }}</span>
            <span class="sure">{{ sure }}sn</span>
          </div>
          <div class="ilerleme-cubugu">
            <div 
              class="ilerleme-dolgu" 
              :style="{ width: `${(sure / plan.cycle) * 100}%` }"
            ></div>
          </div>
        </div>
      </div>

      <div class="plan-meta">
        <small>Oluşturulma: {{ formatTarih(plan.timestamp) }}</small>
      </div>
    </div>
    
    <div v-else class="plan-yok">
      <div class="bos-durum">
        <span class="ikon">⏱️</span>
        <p>Henüz aktif sinyal planı yok</p>
        <small>Sensör verisi göndererek yeni plan oluşturabilirsiniz</small>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { SinyalPlani } from '~/types';

const props = defineProps<{
  plan: SinyalPlani | null;
}>();

const formatTarih = (timestamp: number) => {
  return new Date(timestamp * 1000).toLocaleString('tr-TR');
};
</script>

<style scoped>
.sinyal-plani {
  padding: 15px;
}

.plan-detay {
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  padding: 15px;
  background: #f8f9fa;
}

.plan-baslik {
  margin-bottom: 15px;
  padding-bottom: 10px;
  border-bottom: 1px solid #dee2e6;
}

.plan-baslik h4 {
  margin: 0 0 5px 0;
  color: #2c3e50;
  font-size: 1.1em;
}

.plan-baslik p {
  margin: 2px 0;
  color: #6c757d;
  font-size: 0.9em;
}

.faz-sureleri h5 {
  margin: 0 0 10px 0;
  color: #495057;
  font-size: 1em;
}

.faz-item {
  margin-bottom: 10px;
}

.faz-bilgi {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 5px;
}

.faz-kodu {
  font-weight: bold;
  color: #2c3e50;
  background: #e9ecef;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 0.85em;
}

.sure {
  font-weight: 600;
  color: #007bff;
}

.ilerleme-cubugu {
  width: 100%;
  height: 8px;
  background: #e9ecef;
  border-radius: 4px;
  overflow: hidden;
}

.ilerleme-dolgu {
  height: 100%;
  background: linear-gradient(90deg, #28a745, #20c997);
  transition: width 0.3s ease;
  border-radius: 4px;
}

.plan-meta {
  margin-top: 15px;
  padding-top: 10px;
  border-top: 1px solid #dee2e6;
  text-align: center;
}

.plan-meta small {
  color: #6c757d;
  font-size: 0.8em;
}

.plan-yok {
  text-align: center;
  padding: 30px 20px;
}

.bos-durum {
  color: #6c757d;
}

.bos-durum .ikon {
  font-size: 2em;
  margin-bottom: 10px;
  display: block;
}

.bos-durum p {
  margin: 0 0 5px 0;
  font-weight: 500;
}

.bos-durum small {
  font-size: 0.85em;
}
</style>