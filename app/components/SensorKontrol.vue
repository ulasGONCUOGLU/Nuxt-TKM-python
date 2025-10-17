<!-- components/SensorKontrol.vue -->
<template>
  <div class="sensor-kontrol">
    <div class="sensor-form">
      <h3>Sensör Verisi Gönder</h3>
      
      <div class="input-group">
        <label>Loop 1 (Kuzey-Güney):</label>
        <input v-model.number="sensorData.loops.l1" type="number" min="0" />
      </div>

      <div class="input-group">
        <label>Loop 2 (Doğu-Batı):</label>
        <input v-model.number="sensorData.loops.l2" type="number" min="0" />
      </div>

      <div class="input-group">
        <label>RFID (Öncelikli Araç):</label>
        <input v-model.number="sensorData.rfid" type="number" min="0" />
      </div>

      <div class="input-group">
        <label>Kuyruk Uzunluğu:</label>
        <input v-model.number="sensorData.queue_length" type="number" min="0" />
      </div>

      <button @click="sensorGonder" :disabled="gonderiliyor" class="btn-gonder">
        {{ gonderiliyor ? 'Gönderiliyor...' : 'Sensör Verisi Gönder' }}
      </button>
    </div>

    <!-- Sonuçlar -->
    <div v-if="sonuc" class="sonuc">
      <h4>Son Plan:</h4>
      <pre>{{ JSON.stringify(sonuc.plan, null, 2) }}</pre>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { SensorVerisi, SinyalPlani } from '~/types';

const props = defineProps<{
  kavsak: {
    kavsak_kodu: string;
  };
}>();

const sinyalStore = useSinyalStore();
const gonderiliyor = ref(false);
const sonuc = ref<{ plan: SinyalPlani } | null>(null);

const sensorData = ref<SensorVerisi>({
  intersection_id: props.kavsak.kavsak_kodu,
  loops: {
    l1: 0,
    l2: 0
  },
  rfid: 0,
  queue_length: 0
});

const sensorGonder = async () => {
  gonderiliyor.value = true;
  try {
    const response = await sinyalStore.sensorGuncelle(sensorData.value);
    sonuc.value = response !== undefined ? response : null;
    
    // Formu sıfırla
    sensorData.value.loops.l1 = 0;
    sensorData.value.loops.l2 = 0;
    sensorData.value.rfid = 0;
    sensorData.value.queue_length = 0;
  } catch (error) {
    console.error('Sensör verisi gönderilemedi:', error);
  } finally {
    gonderiliyor.value = false;
  }
};
</script>

<style scoped>
.sensor-kontrol {
  padding: 15px;
}

.input-group {
  margin-bottom: 15px;
}

.input-group label {
  display: block;
  margin-bottom: 5px;
  font-weight: bold;
}

.input-group input {
  width: 100%;
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
}

.btn-gonder {
  width: 100%;
  padding: 12px;
  background: #007bff;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}

.btn-gonder:disabled {
  background: #6c757d;
  cursor: not-allowed;
}

.sonuc {
  margin-top: 20px;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 6px;
}
</style>