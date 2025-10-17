<!-- pages/kavsak/[kod].vue -->
<template>
  <div class="container">
    <div class="header">
      <NuxtLink to="/" class="btn-back">← Ana Sayfaya Dön</NuxtLink>
      <h1>{{ kavsak?.ad }}</h1>
      <p>Kod: {{ kavsak?.kavsak_kodu }}</p>
    </div>

    <div v-if="kavsakStore.yukleniyor" class="loading">
      <div class="spinner"></div>
      <span>Kavşak bilgileri yükleniyor...</span>
    </div>

    <div v-else-if="kavsak" class="kavsak-detay">
      <div class="grid">
        <!-- Sol Kolon -->
        <div class="left-column">
          <!-- Kavşak Bilgileri -->
          <div class="card">
            <h2>Kavşak Bilgileri</h2>
            <KavsakBilgileri :kavsak="kavsak" />
          </div>

          <!-- Gerçek Zamanlı Kontrol -->
          <div class="card">
            <h2>Gerçek Zamanlı Kontrol</h2>
            <SensorKontrol :kavsak="kavsak" />
          </div>
        </div>

        <!-- Sağ Kolon -->
        <div class="right-column">
          <!-- Aktif Sinyal Planı -->
          <div class="card">
            <h2>Aktif Sinyal Planı</h2>
            <SinyalPlani :plan="sinyalStore.aktifPlan" />
          </div>

          <!-- Geçmiş Veriler -->
          <div class="card">
            <h2>Geçmiş Veriler</h2>
            <KavsakGecmisi :kavsakKodu="kavsak.kavsak_kodu" />
          </div>
        </div>
      </div>
    </div>

    <div v-else class="error">
      <div class="error-icon">⚠️</div>
      <h3>Kavşak bulunamadı</h3>
      <p>"{{ $route.params.kod }}" kodlu kavşak sistemde kayıtlı değil.</p>
      <NuxtLink to="/kavsaklar" class="btn-primary">
        Kavşaklar Sayfasına Git
      </NuxtLink>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { Kavsak } from '~/types';

const route = useRoute();
const kavsakKodu = route.params.kod as string;

const kavsakStore = useKavsakStore();
const sinyalStore = useSinyalStore();

const kavsak = computed(() => kavsakStore.seciliKavsak);

onMounted(async () => {
  await kavsakStore.kavsakGetir(kavsakKodu);
});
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
  padding-bottom: 20px;
  border-bottom: 2px solid #e0e0e0;
}

.btn-back {
  display: inline-block;
  margin-bottom: 15px;
  color: #007bff;
  text-decoration: none;
  font-weight: 500;
}

.btn-back:hover {
  text-decoration: underline;
}

.header h1 {
  margin: 0 0 5px 0;
  color: #2c3e50;
}

.header p {
  margin: 0;
  color: #6c757d;
}

.kavsak-detay .grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.left-column,
.right-column {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  padding: 20px;
}

.card h2 {
  margin: 0 0 15px 0;
  color: #2c3e50;
  font-size: 1.2em;
  padding-bottom: 10px;
  border-bottom: 1px solid #e0e0e0;
}

.loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  color: #6c757d;
  gap: 15px;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #e0e0e0;
  border-top: 4px solid #007bff;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.error {
  text-align: center;
  padding: 60px 20px;
  color: #6c757d;
}

.error-icon {
  font-size: 3em;
  margin-bottom: 20px;
}

.error h3 {
  margin: 0 0 10px 0;
  color: #dc3545;
}

.error p {
  margin: 0 0 20px 0;
}

.btn-primary {
  display: inline-block;
  padding: 10px 20px;
  background: #007bff;
  color: white;
  text-decoration: none;
  border-radius: 6px;
  font-weight: 500;
  transition: background-color 0.2s;
}

.btn-primary:hover {
  background: #0056b3;
}

/* Responsive */
@media (max-width: 768px) {
  .kavsak-detay .grid {
    grid-template-columns: 1fr;
  }
  
  .container {
    padding: 15px;
  }
  
  .card {
    padding: 15px;
  }
}
</style>