<script setup lang="ts">
const supabase = useSupabaseClient()
const email = ref('')
const password = ref('')
const loading = ref(false)
const errorMsg = ref('')

const signIn = async () => {
  loading.value = true
  errorMsg.value = ''
  const { data, error } = await supabase.auth.signInWithPassword({
    email: email.value,
    password: password.value,
  })
  loading.value = false

  if (error) {
    errorMsg.value = error.message
    return
  }

  // Giriş başarılı → confirm sayfasına yönlendir
  await navigateTo('/')
}
</script>

<template>
  <div class="login-page">
    <h2>Giriş Yap</h2>
    <form @submit.prevent="signIn">
      <label>
        E-posta:
        <input v-model="email" type="email" required />
      </label>

      <label>
        Şifre:
        <input v-model="password" type="password" required />
      </label>

      <button :disabled="loading" type="submit">
        {{ loading ? 'Giriş yapılıyor...' : 'Giriş Yap' }}
      </button>

      <p v-if="errorMsg" style="color:red">{{ errorMsg }}</p>
    </form>
  </div>
</template>

<style scoped>
.login-page {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 70vh;
}
form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  width: 250px;
}
</style>
