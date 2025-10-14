// composables/useKavsak.js
export const useKavsak = () => {
  const kavsakStore = useKavsakStore()

  const tumKavsaklariGetir = async () => {
    await kavsakStore.tumKavsaklariGetir()
  }

  const kavsakGetir = async (kavsakKodu) => {
    await kavsakStore.kavsakGetir(kavsakKodu)
  }

  return {
    kavsaklar: computed(() => kavsakStore.kavsaklar),
    seciliKavsak: computed(() => kavsakStore.seciliKavsak),
    yukleniyor: computed(() => kavsakStore.yukleniyor),
    tumKavsaklariGetir,
    kavsakGetir
  }
}