import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useThemeStore = defineStore('theme', () => {
  const themeMode = ref(localStorage.getItem('themeMode') || 'auto')
  const currentTheme = ref('dark')
  const serverTimeOffset = ref(parseInt(localStorage.getItem('serverTimeOffset') || '0'))

  const isDark = computed(() => currentTheme.value === 'dark')
  const isLight = computed(() => currentTheme.value === 'light')

  function getCurrentHour() {
    const now = Date.now() + serverTimeOffset.value
    return new Date(now).getHours()
  }

  function applyTheme(theme) {
    currentTheme.value = theme
    document.documentElement.setAttribute('data-theme', theme)
    localStorage.setItem('currentTheme', theme)
  }

  function updateThemeBasedOnTime() {
    const hour = getCurrentHour()
    if (hour >= 6 && hour < 18) {
      applyTheme('light')
    } else {
      applyTheme('dark')
    }
  }

  function calibrateTime(serverTimeStr) {
    try {
      const serverTime = new Date(serverTimeStr).getTime()
      const clientTime = Date.now()
      serverTimeOffset.value = serverTime - clientTime
      localStorage.setItem('serverTimeOffset', serverTimeOffset.value.toString())
    } catch (e) {
      console.error('校准时间失败:', e)
    }
  }

  function setThemeMode(mode) {
    themeMode.value = mode
    localStorage.setItem('themeMode', mode)

    if (mode === 'dark') {
      applyTheme('dark')
    } else if (mode === 'light') {
      applyTheme('light')
    } else if (mode === 'auto') {
      updateThemeBasedOnTime()
    }
  }

  function initTheme() {
    const savedOffset = localStorage.getItem('serverTimeOffset')
    if (savedOffset) {
      serverTimeOffset.value = parseInt(savedOffset)
    }

    const savedMode = localStorage.getItem('themeMode') || 'auto'
    themeMode.value = savedMode

    if (savedMode === 'dark') {
      applyTheme('dark')
    } else if (savedMode === 'light') {
      applyTheme('light')
    } else {
      updateThemeBasedOnTime()
    }
  }

  return {
    themeMode,
    currentTheme,
    serverTimeOffset,
    isDark,
    isLight,
    setThemeMode,
    initTheme,
    updateThemeBasedOnTime,
    calibrateTime,
    getCurrentHour
  }
})
