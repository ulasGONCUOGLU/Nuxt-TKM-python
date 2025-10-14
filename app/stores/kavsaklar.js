// stores/kavsaklar.js
export const useKavsakStore = defineStore('kavsaklar', {
  state: () => ({
    kavsaklar: [],
    seciliKavsak: null,
    yukleniyor: false,
  }),
  actions: {
    async tumKavsaklariGetir() {
      this.yukleniyor = true
      try {
        const { data, error } = await useFetch('/api/kavsaklar', {
          baseURL: 'http://localhost:7000' // Backend API base URL
        })
        if (error.value) throw new Error(error.value.message)
        this.kavsaklar = data.value.kavsaklar
      } catch (error) {
        console.error('Kavşaklar yüklenirken hata:', error)
      } finally {
        this.yukleniyor = false
      }
    },
    async kavsakGetir(kavsakKodu) {
      this.yukleniyor = true
      try {
        const { data, error } = await useFetch(`/api/kavsak/${kavsakKodu}`, {
          baseURL: 'http://localhost:7000'
        })
        if (error.value) throw new Error(error.value.message)
        this.seciliKavsak = data.value
      } catch (error) {
        console.error('Kavşak detayı yüklenirken hata:', error)
      } finally {
        this.yukleniyor = false
      }
    }
  }
})