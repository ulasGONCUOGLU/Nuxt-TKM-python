<!-- pages/index.vue -->
<template>
  <div>
    <h1>Trafik Sinyalizasyon Sistemi</h1>
    <div class="container">
      <div class="kavsak-listesi">
        <h2>Kavşaklar</h2>
        <ul v-if="!yukleniyor">
          <li v-for="kavsak in kavsaklar" :key="kavsak.id">
            <NuxtLink :to="`/kavsak/${kavsak.kavsak_kodu}`">
              {{ kavsak.ad }} ({{ kavsak.kavsak_kodu }})
            </NuxtLink>
            <p>Durum: {{ kavsak.durum }}</p>
          </li>
        </ul>
        <p v-else>Yükleniyor...</p>
      </div>
      <div class="harita">
        <Harita :kavsaklar="kavsaklar" />
      </div>
    </div>
  </div>
</template>

<script setup>
const { kavsaklar, yukleniyor, tumKavsaklariGetir } = useKavsak()

onMounted(async () => {
  await tumKavsaklariGetir()
})
</script>