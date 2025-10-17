<!-- components/SistemSaglik.vue -->
<template>
  <div class="sistem-saglik">
    <div v-if="saglikYukleniyor" class="loading">Sistem kontrol ediliyor...</div>
    
    <div v-else-if="saglik" class="saglik-durum">
      <div class="durum-item" :class="saglik.veritabani">
        <strong>Veritabanı:</strong> {{ saglik.veritabani }}
      </div>
      <div class="durum-item" :class="saglik.maestro">
        <strong>Maestro:</strong> {{ saglik.maestro }}
      </div>
      <div class="durum-item">
        <strong>Durum:</strong> {{ saglik.durum }}
      </div>
      <div class="durum-item">
        <strong>Son Kontrol:</strong> {{ saglik.zaman_damgasi }}
      </div>
    </div>

    <div v-else class="error">Sistem durumu alınamadı</div>

    <button @click="saglikKontrol" class="btn-yenile">
      Yenile
    </button>
  </div>
</template>

<script setup lang="ts">
import type { SistemSaglik } from '~/types';

const sinyalStore = useSinyalStore();
const saglik = ref<SistemSaglik | null>(null);
const saglikYukleniyor = ref(false);

const saglikKontrol = async () => {
  saglikYukleniyor.value = true;
  try {
    saglik.value = await sinyalStore.sistemSaglikKontrol();
  } catch (error) {
    console.error('Sistem sağlık kontrolü başarısız:', error);
  } finally {
    saglikYukleniyor.value = false;
  }
};

// Bileşen yüklendiğinde kontrol et
onMounted(() => {
  saglikKontrol();
});
</script>

<style scoped>
.saglik-durum {
  margin-bottom: 15px;
}

.durum-item {
  padding: 8px;
  margin-bottom: 5px;
  border-radius: 4px;
}

.durum-item.ok { background: #d4edda; color: #155724; }
.durum-item.error { background: #f8d7da; color: #721c24; }

.btn-yenile {
  padding: 8px 16px;
  background: #28a745;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}
</style>