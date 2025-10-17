// stores/sinyal.store.ts
import type { SinyalPlani, SensorVerisi, SistemSaglik } from '~/types';

export const useSinyalStore = defineStore('sinyal', () => {
  const aktifPlan = ref<SinyalPlani | null>(null);
  const realTimeData = ref({});
  const backendUrl = useRuntimeConfig().public.backendUrl;

  // Sensör verisi gönder
  const sensorGuncelle = async (payload: SensorVerisi) => {
    try {
      const { data } = await useFetch<{ plan: SinyalPlani }>(`${backendUrl}/sensor/update`, {
        method: 'POST',
        body: payload
      });
      if (data.value) {
        aktifPlan.value = data.value.plan;
      }
      return data.value;
    } catch (error) {
      console.error('Sensör güncelleme hatası:', error);
      throw error;
    }
  };

  // Sistem sağlık kontrolü
  const sistemSaglikKontrol = async (): Promise<SistemSaglik | null> => {
    try {
      const { data } = await useFetch<SistemSaglik>(`${backendUrl}/saglik`);
      return data.value ?? null;
    } catch (error) {
      console.error('Sistem sağlık kontrol hatası:', error);
      return null;
    }
  };

  return {
    aktifPlan,
    realTimeData,
    sensorGuncelle,
    sistemSaglikKontrol
  };
});