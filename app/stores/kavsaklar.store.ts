// stores/kavsaklar.store.ts
import type { Kavsak } from '~/types';

export const useKavsakStore = defineStore('kavsaklar', () => {
  const kavsaklar = ref<Kavsak[]>([]);
  const seciliKavsak = ref<Kavsak | null>(null);
  const yukleniyor = ref(false);
  const backendUrl = useRuntimeConfig().public.backendUrl;

  // Tüm kavşakları getir
  const tumKavsaklariGetir = async () => {
    yukleniyor.value = true;
    try {
      const { data } = await useFetch<{ kavsaklar: Kavsak[] }>(`${backendUrl}/kavsaklar`);
      kavsaklar.value = data.value?.kavsaklar || [];
    } catch (error) {
      console.error('Kavşaklar yüklenirken hata:', error);
    } finally {
      yukleniyor.value = false;
    }
  };

  // Kavşak detayını getir
  const kavsakGetir = async (kavsakKodu: string) => {
    yukleniyor.value = true;
    try {
      const { data } = await useFetch<Kavsak>(`${backendUrl}/kavsak/${kavsakKodu}`);
      seciliKavsak.value = data.value ?? null;
    } catch (error) {
      console.error('Kavşak detayı yüklenirken hata:', error);
    } finally {
      yukleniyor.value = false;
    }
  };

  // Kavşak geçmişini getir
  const kavsakGecmisGetir = async (kavsakKodu: string) => {
    try {
      const { data } = await useFetch(`${backendUrl}/kavsak/${kavsakKodu}/gecmis`);
      return data.value;
    } catch (error) {
      console.error('Kavşak geçmişi yüklenirken hata:', error);
      return null;
    }
  };

  return {
    kavsaklar,
    seciliKavsak,
    yukleniyor,
    tumKavsaklariGetir,
    kavsakGetir,
    kavsakGecmisGetir
  };
});