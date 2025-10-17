// composables/useBackend.ts
export const useBackend = () => {
  const backendUrl = useRuntimeConfig().public.backendUrl

  const apiIstek = async (endpoint: string, options: any = {}) => {
    try {
      const { data, error } = await useFetch(`${backendUrl}${endpoint}`, {
        ...options,
        headers: {
          'Content-Type': 'application/json',
          ...options.headers
        }
      })

      if (error.value) {
        throw new Error(error.value.message)
      }

      return data.value
    } catch (error) {
      console.error(`API İstek Hatası (${endpoint}):`, error)
      throw error
    }
  }

  return {
    apiIstek
  }
}