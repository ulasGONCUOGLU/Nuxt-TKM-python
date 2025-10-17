<!-- components/Harita.vue -->
<template>
  <div id="harita" style="height: 400px; width: 100%;"></div>
</template>

<script setup lang="ts">
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'

// Marker icon sorununu çöz
delete (L.Icon.Default.prototype as any)._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

const props = defineProps({
  kavsaklar: {
    type: Array as () => any[],
    default: () => []
  },
  seciliKavsak: {
    type: Object as () => any,
    default: null
  },
  yeniKavsakKonum: {
    type: Object as () => { enlem: number; boylam: number },
    default: () => ({ enlem: 37.7844, boylam: 29.0920 })
  }
});

const emit = defineEmits<{
  'konum-sec': [konum: { lat: number; lng: number }]
}>();

let harita: L.Map | null = null;
let layerGroup: L.LayerGroup | null = null;
let yeniKonumMarker: L.Marker | null = null;

onMounted(() => {
  // Haritayı oluştur
  harita = L.map('harita').setView([props.yeniKavsakKonum.enlem, props.yeniKavsakKonum.boylam], 13);

  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap contributors'
  }).addTo(harita);

  layerGroup = L.layerGroup().addTo(harita);
  
  // Yeni konum marker'ını ekle
  yeniKonumMarker = L.marker([props.yeniKavsakKonum.enlem, props.yeniKavsakKonum.boylam])
    .addTo(harita)
    .bindPopup('Yeni Kavşak Konumu')
    .openPopup();

  // Tıklama olayını ekle
  harita.on('click', (e: L.LeafletMouseEvent) => {
    const { lat, lng } = e.latlng;
    
    // Yeni konum marker'ını güncelle
    if (yeniKonumMarker) {
      yeniKonumMarker.setLatLng([lat, lng]);
    } else {
      yeniKonumMarker = L.marker([lat, lng])
        .addTo(harita!)
        .bindPopup('Yeni Kavşak Konumu')
        .openPopup();
    }
    
    // Emit event
    emit('konum-sec', { lat, lng });
  });

  kavsaklariHaritayaEkle();
});

// Kavşaklar değiştiğinde haritayı güncelle
watch(() => props.kavsaklar, () => {
  kavsaklariHaritayaEkle();
});

// Yeni konum değiştiğinde marker'ı güncelle
watch(() => props.yeniKavsakKonum, (newKonum) => {
  if (yeniKonumMarker && harita) {
    yeniKonumMarker.setLatLng([newKonum.enlem, newKonum.boylam]);
    harita.setView([newKonum.enlem, newKonum.boylam], 13);
  }
});

const kavsaklariHaritayaEkle = () => {
  if (!harita || !layerGroup) return;

  // Önceki işaretçileri temizle (yeni konum marker'ı hariç)
  layerGroup.clearLayers();

  props.kavsaklar.forEach((kavsak: any) => {
    const marker = L.marker([kavsak.enlem, kavsak.boylam])
      .addTo(layerGroup!)
      .bindPopup(`
        <b>${kavsak.ad}</b><br>
        <small>${kavsak.kavsak_kodu}</small><br>
        <em>${kavsak.durum}</em>
      `);

    // Seçili kavşak vurgulama
    if (props.seciliKavsak && props.seciliKavsak.id === kavsak.id) {
      marker.openPopup();
    }
  });
};
</script>