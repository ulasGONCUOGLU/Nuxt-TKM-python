<!-- components/Harita.vue -->
<template>
  <div id="harita" style="height: 500px; width: 100%;"></div>
</template>

<script setup>
import 'leaflet/dist/leaflet.css'
import L from 'leaflet'

const props = defineProps({
  kavsaklar: {
    type: Array,
    default: () => []
  }
})

let harita = null
onMounted(() => {
  harita = L.map('harita').setView([37.7844, 29.0920], 13) // Denizli merkez

  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap contributors'
  }).addTo(harita)

  // Kavşakları haritaya ekle
  props.kavsaklar.forEach(kavsak => {
    L.marker([kavsak.enlem, kavsak.boylam])
      .addTo(harita)
      .bindPopup(`
        <b>${kavsak.ad}</b><br>
        <a href="/kavsak/${kavsak.kavsak_kodu}">Detay</a>
      `)
  })
})

// Kavşaklar değiştiğinde haritayı güncelle
watch(() => props.kavsaklar, (yeniKavsaklar) => {
  if (harita) {
    harita.eachLayer((layer) => {
      if (layer instanceof L.Marker) {
        harita.removeLayer(layer)
      }
    })
    yeniKavsaklar.forEach(kavsak => {
      L.marker([kavsak.enlem, kavsak.boylam])
        .addTo(harita)
        .bindPopup(`
          <b>${kavsak.ad}</b><br>
          <a href="/kavsak/${kavsak.kavsak_kodu}">Detay</a>
        `)
    })
  }
})
</script>