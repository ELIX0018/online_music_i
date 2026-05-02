import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '../api'
import { useThemeStore } from './theme'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const isChecked = ref(false)

  const isLoggedIn = computed(() => user.value !== null)

  function calibrateTimeWithServer(serverData) {
    if (serverData && serverData.server_time) {
      const themeStore = useThemeStore()
      themeStore.calibrateTime(serverData.server_time)
      
      if (themeStore.themeMode === 'auto') {
        themeStore.updateThemeBasedOnTime()
      }
    }
  }

  async function checkAuth() {
    try {
      const response = await api.get('/user')
      if (response.data.code === 200) {
        user.value = response.data.data
        calibrateTimeWithServer(response.data.data)
      } else {
        user.value = null
      }
    } catch {
      user.value = null
    }
    isChecked.value = true
  }

  async function login(username, password) {
    const response = await api.post('/login', { username, password })
    if (response.data.code === 200) {
      user.value = response.data.data
      calibrateTimeWithServer(response.data.data)
      return { success: true }
    } else {
      return { success: false, message: response.data.msg }
    }
  }

  async function register(username, password) {
    const response = await api.post('/register', { username, password })
    if (response.data.code === 200) {
      return { success: true }
    } else {
      return { success: false, message: response.data.msg }
    }
  }

  async function logout() {
    try {
      await api.post('/logout')
    } catch {}
    user.value = null
  }

  async function testApiUrl(apiUrl) {
    try {
      const response = await api.post('/test_api', { api_url: apiUrl })
      return { 
        success: response.data.success, 
        message: response.data.msg,
        api_type: response.data.api_type,
        description: response.data.description
      }
    } catch (e) {
      return { 
        success: false, 
        message: e.response?.data?.msg || '网络错误，请稍后重试',
        api_type: e.response?.data?.api_type
      }
    }
  }

  async function updateApiUrl(apiUrl, kugouApiUrl = null) {
    const payload = {}
    if (apiUrl !== undefined && apiUrl !== null) {
      payload.api_url = apiUrl
    }
    if (kugouApiUrl !== undefined && kugouApiUrl !== null) {
      payload.kugou_api_url = kugouApiUrl
    }
    
    const response = await api.put('/api_url', payload)
    if (response.data.code === 200) {
      if (user.value) {
        if (apiUrl !== undefined && apiUrl !== null) {
          user.value.api_url = apiUrl
        }
        if (kugouApiUrl !== undefined && kugouApiUrl !== null) {
          user.value.kugou_api_url = kugouApiUrl
        }
      }
      return { success: true }
    } else {
      return { success: false, message: response.data.msg }
    }
  }

  return {
    user,
    isChecked,
    isLoggedIn,
    checkAuth,
    login,
    register,
    logout,
    testApiUrl,
    updateApiUrl
  }
})
