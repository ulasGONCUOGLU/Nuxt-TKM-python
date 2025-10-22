<!-- layouts/default.vue -->
<template>
  <div class="layout">
    <header class="header">
      <div class="container">
        <h1>🚦 Denizli Trafik</h1>
        <nav class="nav">
          <NuxtLink to="/">Ana Sayfa</NuxtLink>
          <NuxtLink to="/kavsaklar">Kavşaklar</NuxtLink>
          <!-- <NuxtLink to="/yonetim">Yönetim</NuxtLink> -->
        </nav>
      </div>
    </header>

    <main class="main">
      <slot />
    </main>

    <footer class="footer">
      <div class="container">
        <p>Denizli Belediyesi - Akıllı Ulaşım Sistemi © 2025</p>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  background: #2c3e50;
  color: white;
  padding: 1rem 0;
}

.header .container {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.nav a {
  color: white;
  text-decoration: none;
  margin-left: 20px;
}

.nav a:hover {
  text-decoration: underline;
}

.main {
  flex: 1;
  background: #f8f9fa;
}

.footer {
  background: #343a40;
  color: white;
  text-align: center;
  padding: 1rem 0;
}
</style>