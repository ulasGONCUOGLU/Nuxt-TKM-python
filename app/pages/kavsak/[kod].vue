<!-- pages/kavsak/[kod].vue -->
<template>
  <div>
    <NuxtLink to="/">← Geri</NuxtLink>
    <div v-if="yukleniyor">Yükleniyor...</div>
    <div v-else-if="seciliKavsak">
      <h1>{{ seciliKavsak.ad }}</h1>
      <p>Kod: {{ seciliKavsak.kavsak_kodu }}</p>
      <p>Durum: {{ seciliKavsak.durum }}</p>
      <p>Çalışma Modu: {{ seciliKavsak.calisma_modu }}</p>

      <h2>Fazlar</h2>
      <ul>
        <li v-for="faz in seciliKavsak.kavsak_fazlari" :key="faz.id">
          {{ faz.faz_adi }} ({{ faz.faz_kodu }}) - Min: {{ faz.min_yesil }}s, Max: {{ faz.max_yesil }}s
        </li>
      </ul>

      <h2>Son Sinyal Planları</h2>
      <ul>
        <li v-for="plan in sinyalPlanlari" :key="plan.id">
          {{ plan.uygulama_tarihi }} - {{ plan.mod }} ({{ plan.algoritma }})
          <pre>{{ plan.faz_sureleri }}</pre>
        </li>
      </ul>

      <h2>Son Sensör Verileri</h2>
      <ul>
        <li v-for="kayit in sensorKayitlari" :key="kayit.id">
          {{ kayit.kayit_tarihi }} - Araç: {{ kayit.arac_sayisi }}, Öncelikli: {{ kayit.oncelikli_arac_sayisi }}
        </li>
      </ul>
    </div>
    <div v-else>Kavşak bulunamadı.</div>
  </div>
</template>

<script setup>
const route = useRoute()
const kod = route.params.kod

const { seciliKavsak, yukleniyor, kavsakGetir } = useKavsak()

// Kavşak detayını yükle
onMounted(async () => {
  await kavsakGetir(kod)
})

// Sinyal planları ve sensör kayıtları için ayrı store'lar kullanabiliriz.
// Şimdilik, kavşak detayı içinde geçmiş verileri de alalım.

const sinyalPlanlari = ref([])
const sensorKayitlari = ref([])

// Kavşak detayı yüklendikten sonra geçmiş verileri çek
watch(seciliKavsak, async (yeniKavsak) => {
  if (yeniKavsak) {
    // Geçmiş verileri çek
    const { data } = await useFetch(`/api/kavsak/${kod}/gecmis`, {
      baseURL: 'http://localhost:7000'
    })
    if (data.value) {
      sinyalPlanlari.value = data.value.sinyal_planlari
      sensorKayitlari.value = data.value.sensor_kayitlari
    }
  }
})
</script>