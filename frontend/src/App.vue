<template>
  <div id="app">
    <CommentBanner v-if="isLoggedIn" />
    <header class="header" :class="{ 'has-banner': isLoggedIn }">
      <div class="container">
        <h1 class="logo" @click="goHome">🎵 在线音乐</h1>
        <div v-if="isLoggedIn && showSearch" class="search-container">
          <input 
            v-model="searchKeyword" 
            type="text" 
            placeholder="🔍 搜索音乐..."
            class="search-input"
            @keyup.enter="handleSearch"
          />
          <button @click="handleSearch" class="search-btn">搜索</button>
        </div>
        <nav v-if="isLoggedIn">
          <router-link to="/" class="nav-link">首页</router-link>
          <router-link to="/favorites" class="nav-link">收藏夹</router-link>
          <router-link to="/player" class="nav-link">播放</router-link>
          <router-link to="/settings" class="nav-link">设置</router-link>
          <button @click="logout" class="logout-btn">退出</button>
        </nav>
      </div>
    </header>
    <main class="main-content" :class="{ 'has-banner': isLoggedIn }">
      <router-view />
    </main>
    <MusicPlayer v-if="isLoggedIn" />
    <LyricFloat v-if="isLoggedIn" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from './stores/auth'
import { useThemeStore } from './stores/theme'
import MusicPlayer from './components/MusicPlayer.vue'
import LyricFloat from './components/LyricFloat.vue'
import CommentBanner from './components/CommentBanner.vue'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const themeStore = useThemeStore()

const isLoggedIn = computed(() => authStore.isLoggedIn)
const isDark = computed(() => themeStore.isDark)
const user = computed(() => authStore.user)

const showSearch = computed(() => {
  return user.value?.api_url && user.value.api_url.trim() !== ''
})

const searchKeyword = ref('')

const goHome = () => {
  if (isLoggedIn.value) {
    router.push('/')
  }
}

const logout = async () => {
  await authStore.logout()
  router.push('/login')
}

const handleSearch = () => {
  const keyword = searchKeyword.value.trim()
  if (keyword) {
    router.push({
      path: '/search',
      query: { keyword: keyword }
    })
  }
}

watch(() => route.query, (query) => {
  if (route.path === '/search' && query.keyword) {
    searchKeyword.value = query.keyword
  }
}, { immediate: true })

onMounted(() => {
  authStore.checkAuth()
  themeStore.initTheme()
})
</script>

<style>
:root {
  --bg-primary: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
  --bg-secondary: rgba(0, 0, 0, 0.3);
  --bg-card: rgba(255, 255, 255, 0.05);
  --bg-card-hover: rgba(255, 255, 255, 0.1);
  --bg-overlay: rgba(0, 0, 0, 0.6);
  --text-primary: #ffffff;
  --text-secondary: rgba(255, 255, 255, 0.8);
  --text-muted: rgba(255, 255, 255, 0.6);
  --text-muted-light: rgba(255, 255, 255, 0.4);
  --accent-primary: #e94560;
  --accent-secondary: #ff6b6b;
  --accent-gradient: linear-gradient(45deg, #e94560, #ff6b6b);
  --accent-light: rgba(233, 69, 96, 0.3);
  --border-color: rgba(255, 255, 255, 0.1);
  --input-bg: rgba(255, 255, 255, 0.05);
  --input-border: rgba(255, 255, 255, 0.1);
}

[data-theme="light"] {
  --bg-primary: linear-gradient(135deg, #f5f5f7 0%, #e8e8ed 100%);
  --bg-secondary: rgba(255, 255, 255, 0.8);
  --bg-card: rgba(0, 0, 0, 0.03);
  --bg-card-hover: rgba(0, 0, 0, 0.06);
  --bg-overlay: rgba(255, 255, 255, 0.7);
  --text-primary: #1a1a2e;
  --text-secondary: rgba(26, 26, 46, 0.85);
  --text-muted: rgba(26, 26, 46, 0.6);
  --text-muted-light: rgba(26, 26, 46, 0.4);
  --accent-primary: #e94560;
  --accent-secondary: #ff6b6b;
  --accent-gradient: linear-gradient(45deg, #e94560, #ff6b6b);
  --accent-light: rgba(233, 69, 96, 0.15);
  --border-color: rgba(0, 0, 0, 0.08);
  --input-bg: rgba(0, 0, 0, 0.03);
  --input-border: rgba(0, 0, 0, 0.1);
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  background: var(--bg-primary);
  min-height: 100vh;
  color: var(--text-primary);
  transition: background 0.3s ease, color 0.3s ease;
}

#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  background: var(--bg-secondary);
  backdrop-filter: blur(10px);
  padding: 15px 0;
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
  transition: background 0.3s ease;
}

.header.has-banner {
  top: 44px;
}

@media (max-width: 768px) {
  .header.has-banner {
    top: 40px;
  }
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.logo {
  font-size: 24px;
  font-weight: bold;
  cursor: pointer;
  background: var(--accent-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

nav {
  display: flex;
  align-items: center;
  gap: 20px;
}

.nav-link {
  color: var(--text-secondary);
  text-decoration: none;
  padding: 8px 16px;
  border-radius: 20px;
  transition: all 0.3s ease;
}

.nav-link:hover,
.nav-link.router-link-active {
  color: var(--text-primary);
  background: var(--accent-light);
}

.logout-btn {
  background: var(--accent-primary);
  color: #fff;
  border: none;
  padding: 8px 20px;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.logout-btn:hover {
  background: var(--accent-secondary);
}

.search-container {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0 20px;
}

.search-input {
  padding: 8px 16px;
  border: 1px solid var(--input-border);
  border-radius: 20px;
  background: var(--input-bg);
  color: var(--text-primary);
  font-size: 14px;
  width: 200px;
  transition: all 0.3s ease;
}

.search-input:focus {
  outline: none;
  border-color: var(--accent-primary);
  background: var(--bg-card-hover);
  width: 250px;
}

.search-input::placeholder {
  color: var(--text-muted-light);
}

.search-btn {
  padding: 8px 16px;
  border: none;
  border-radius: 20px;
  background: var(--accent-primary);
  color: #fff;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.search-btn:hover {
  background: var(--accent-secondary);
  transform: translateY(-1px);
}

.main-content {
  flex: 1;
  padding-top: 80px;
  padding-bottom: 120px;
}

.main-content.has-banner {
  padding-top: 124px;
}

@media (max-width: 768px) {
  .main-content.has-banner {
    padding-top: 120px;
  }
}
</style>
