// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: '2025-07-15',
  devtools: { enabled: true },
  modules: ['@nuxtjs/supabase', '@nuxtjs/leaflet', '@pinia/nuxt'],
  
  supabase: {
    redirect: false,
    redirectOptions: {
      login: '/auth',
      callback: '/confirm'
    }
  },

  runtimeConfig: {
    public: {
      backendUrl: process.env.BACKEND_URL || 'http://localhost:7000',
    }
  }
})