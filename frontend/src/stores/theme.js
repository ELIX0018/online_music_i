import { defineStore } from 'pinia'
import { ref, computed, watch } from 'vue'

export const useThemeStore = defineStore('theme', () => {
  const themeMode = ref(localStorage.getItem('themeMode') || 'auto')
  const currentTheme = ref('dark')

  const isDark = computed(() => currentTheme.value === 'dark')
  const isLight = computed(() => currentTheme.value === 'light')

  function applyTheme(theme) {
    currentTheme.value = theme
    document.documentElement.setAttribute('data-theme', theme)
    localStorage.setItem('currentTheme', theme)
  }

  function updateThemeBasedOnTime() {
    const hour = new Date().getHours()
    if (hour >= 6 && hour < 18) {
      applyTheme('light')
    } else {
      applyTheme('dark')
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
    isDark,
    isLight,
    setThemeMode,
    initTheme,
    updateThemeBasedOnTime
  }
})
