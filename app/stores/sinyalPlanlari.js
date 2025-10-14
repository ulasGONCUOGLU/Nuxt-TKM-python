// stores/sinyalPlanlari.js
export const useSinyalPlanlariStore = defineStore('sinyalPlanlari', {
  state: () => ({
    planlar: [],
    yukleniyor: false,
  }),
  actions: {
    async kavsakPlanlariGetir(kavsakKodu) {
      this.yukleniyor = true
      try {
        const { data, error } = await useFetch(`/api/kavsak/${kavsakKodu}/gecmis`, {
          baseURL: 'http://localhost:7000'
        })
        if (error.value) throw new Error(error.value.message)
        this.planlar = data.value.sinyal_planlari
      } catch (error) {
        console.error('Sinyal planları yüklenirken hata:', error)
      } finally {
        this.yukleniyor = false
      }
    }
  }
})