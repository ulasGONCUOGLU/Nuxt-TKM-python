<!-- components/KavsakBilgileri.vue -->
<template>
  <div class="kavsak-bilgileri">
    <div class="bilgi-grid">
      <div class="bilgi-item">
        <label>Kavşak Kodu:</label>
        <span>{{ kavsak.kavsak_kodu }}</span>
      </div>
      <div class="bilgi-item">
        <label>Durum:</label>
        <span :class="['durum-badge', kavsak.durum]">{{ kavsak.durum }}</span>
      </div>
      <div class="bilgi-item">
        <label>Çalışma Modu:</label>
        <span>{{ kavsak.calisma_modu }}</span>
      </div>
      <div class="bilgi-item">
        <label>Çevrim Süresi:</label>
        <span>{{ kavsak.cevrim_suresi }} sn</span>
      </div>
      <div class="bilgi-item">
        <label>Kayıp Süre:</label>
        <span>{{ kavsak.kayip_sure }} sn</span>
      </div>
      <div class="bilgi-item">
        <label>Koordinatlar:</label>
        <span>{{ kavsak.enlem }}, {{ kavsak.boylam }}</span>
      </div>
      <div class="bilgi-item full-width">
        <label>Adres:</label>
        <span>{{ kavsak.adres || 'Belirtilmemiş' }}</span>
      </div>
    </div>

    <!-- Faz Özeti -->
    <div v-if="kavsak.kavsak_fazlari && kavsak.kavsak_fazlari.length > 0" class="faz-ozet">
      <h4>Fazlar</h4>
      <div class="faz-listesi">
        <div 
          v-for="faz in kavsak.kavsak_fazlari" 
          :key="faz.id" 
          class="faz-oge"
        >
          <div class="faz-baslik">
            <span class="faz-kodu">{{ faz.faz_kodu }}</span>
            <span class="faz-adi">{{ faz.faz_adi }}</span>
          </div>
          <div class="faz-sureler">
            <span>Min: {{ faz.min_yesil }}sn</span>
            <span>Max: {{ faz.max_yesil }}sn</span>
            <span>Sarı: {{ faz.sari_sure }}sn</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { Kavsak } from '~/types';

defineProps<{
  kavsak: Kavsak;
}>();
</script>

<style scoped>
.kavsak-bilgileri {
  padding: 10px 0;
}

.bilgi-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-bottom: 20px;
}

.bilgi-item {
  display: flex;
  flex-direction: column;
}

.bilgi-item.full-width {
  grid-column: 1 / -1;
}

.bilgi-item label {
  font-weight: 600;
  color: #495057;
  font-size: 0.85em;
  margin-bottom: 4px;
}

.bilgi-item span {
  color: #2c3e50;
  font-size: 0.9em;
}

.durum-badge {
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 0.8em;
  font-weight: 500;
  text-transform: capitalize;
}

.durum-badge.aktif {
  background: #d4edda;
  color: #155724;
}

.durum-badge.pasif {
  background: #f8d7da;
  color: #721c24;
}

.durum-badge.bakim {
  background: #fff3cd;
  color: #856404;
}

.faz-ozet h4 {
  margin: 0 0 10px 0;
  color: #2c3e50;
  font-size: 1em;
}

.faz-listesi {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.faz-oge {
  border: 1px solid #e0e0e0;
  border-radius: 6px;
  padding: 10px;
  background: #f8f9fa;
}

.faz-baslik {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}

.faz-kodu {
  background: #007bff;
  color: white;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 0.8em;
  font-weight: bold;
}

.faz-adi {
  font-weight: 500;
  color: #495057;
  font-size: 0.9em;
}

.faz-sureler {
  display: flex;
  gap: 12px;
  font-size: 0.8em;
  color: #6c757d;
}

.faz-sureler span {
  background: white;
  padding: 2px 6px;
  border-radius: 4px;
}
</style>