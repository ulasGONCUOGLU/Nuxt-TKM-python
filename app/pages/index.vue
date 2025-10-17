<!-- pages/index.vue -->
<template>
  <div class="container">
    <header class="header">
      <h1>🚦 Trafik Sinyalizasyon Sistemi</h1>
      <p>Denizli Akıllı Ulaşım Yönetim Sistemi</p>
    </header>

    <div class="grid">
      <!-- Kavşak Listesi -->
      <div class="card">
        <h2>Kavşaklar</h2>
        <div v-if="kavsakStore.yukleniyor" class="loading">Yükleniyor...</div>
        <div v-else class="kavsak-listesi">
          <div 
            v-for="kavsak in kavsakStore.kavsaklar" 
            :key="kavsak.id"
            class="kavsak-item"
            @click="kavsakSec(kavsak)"
            :class="{ active: seciliKavsak?.id === kavsak.id }"
          >
            <h3>{{ kavsak.ad }}</h3>
            <p>Kod: {{ kavsak.kavsak_kodu }}</p>
            <p>Durum: <span :class="kavsak.durum">{{ kavsak.durum }}</span></p>
            <p>Mod: {{ kavsak.calisma_modu }}</p>
          </div>
        </div>
      </div>

      <!-- Harita -->
      <div class="card">
        <h2>Harita Görünümü</h2>
        <ClientOnly>
          <Harita :kavsaklar="kavsakStore.kavsaklar" :seciliKavsak="seciliKavsak" />
        </ClientOnly>
      </div>

      <!-- Seçili Kavşak Detayları -->
      <div v-if="seciliKavsak" class="card">
        <h2>{{ seciliKavsak.ad }} Detayları</h2>
        <div class="kavsak-detay">
          <div class="detay-grid">
            <div class="detay-item">
              <label>Kavşak Kodu:</label>
              <span>{{ seciliKavsak.kavsak_kodu }}</span>
            </div>
            <div class="detay-item">
              <label>Durum:</label>
              <span :class="seciliKavsak.durum">{{ seciliKavsak.durum }}</span>
            </div>
            <div class="detay-item">
              <label>Çalışma Modu:</label>
              <span>{{ seciliKavsak.calisma_modu }}</span>
            </div>
            <div class="detay-item">
              <label>Çevrim Süresi:</label>
              <span>{{ seciliKavsak.cevrim_suresi }} sn</span>
            </div>
          </div>

          <!-- Fazlar -->
          <h3>Fazlar</h3>
          <div class="fazlar">
            <div v-for="faz in seciliKavsak.kavsak_fazlari || []" :key="faz.id" class="faz">
              <h4>{{ faz.faz_adi }} ({{ faz.faz_kodu }})</h4>
              <p>Min Yeşil: {{ faz.min_yesil }}sn</p>
              <p>Max Yeşil: {{ faz.max_yesil }}sn</p>
              <p>Sarı: {{ faz.sari_sure }}sn</p>
            </div>
          </div>

          <NuxtLink :to="`/kavsak/${seciliKavsak.kavsak_kodu}`" class="btn-detay">
            Detaylı Görünüm →
          </NuxtLink>
        </div>
      </div>

      <!-- Sistem Durumu -->
      <div class="card">
        <h2>Sistem Durumu</h2>
        <SistemSaglik />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { Kavsak } from '~/types';

const kavsakStore = useKavsakStore();
const seciliKavsak = ref<Kavsak | null>(null);

// Sayfa yüklendiğinde kavşakları getir
onMounted(async () => {
  await kavsakStore.tumKavsaklariGetir();
  if (kavsakStore.kavsaklar.length > 0) {
    seciliKavsak.value = kavsakStore.kavsaklar[0] ?? null;
  }
});

const kavsakSec = (kavsak: Kavsak) => {
  seciliKavsak.value = kavsak;
};
</script>

<style scoped>
.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.header {
  text-align: center;
  margin-bottom: 30px;
}

.grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.card {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.kavsak-listesi {
  max-height: 400px;
  overflow-y: auto;
}

.kavsak-item {
  padding: 15px;
  border: 1px solid #ddd;
  border-radius: 6px;
  margin-bottom: 10px;
  cursor: pointer;
  transition: all 0.3s;
}

.kavsak-item:hover {
  background: #f5f5f5;
}

.kavsak-item.active {
  border-color: #007bff;
  background: #e7f3ff;
}

.detay-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-bottom: 20px;
}

.fazlar {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 15px;
  margin-bottom: 20px;
}

.faz {
  padding: 15px;
  background: #f8f9fa;
  border-radius: 6px;
  border-left: 4px solid #007bff;
}

.btn-detay {
  display: inline-block;
  padding: 10px 20px;
  background: #007bff;
  color: white;
  text-decoration: none;
  border-radius: 6px;
  text-align: center;
}

.aktif { color: green; }
.pasif { color: red; }
.bakim { color: orange; }
.ariza { color: red; }
</style>