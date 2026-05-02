<template>
  <div id="app">
    <header class="header">
      <div class="container">
        <h1 class="logo" @click="goHome">🎵 在线音乐</h1>
        <nav v-if="isLoggedIn">
          <router-link to="/" class="nav-link">首页</router-link>
          <router-link to="/favorites" class="nav-link">收藏夹</router-link>
          <router-link to="/settings" class="nav-link">设置</router-link>
          <button @click="logout" class="logout-btn">退出</button>
        </nav>
      </div>
    </header>
    <main class="main-content">
      <router-view />
    </main>
    <MusicPlayer v-if="isLoggedIn" />
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from './stores/auth'
import MusicPlayer from './components/MusicPlayer.vue'

const router = useRouter()
const authStore = useAuthStore()

const isLoggedIn = computed(() => authStore.isLoggedIn)

const goHome = () => {
  if (isLoggedIn.value) {
    router.push('/')
  }
}

const logout = async () => {
  await authStore.logout()
  router.push('/login')
}

onMounted(() => {
  authStore.checkAuth()
})
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
  min-height: 100vh;
  color: #fff;
}

#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  background: rgba(0, 0, 0, 0.3);
  backdrop-filter: blur(10px);
  padding: 15px 0;
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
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
  background: linear-gradient(45deg, #e94560, #ff6b6b);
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
  color: rgba(255, 255, 255, 0.8);
  text-decoration: none;
  padding: 8px 16px;
  border-radius: 20px;
  transition: all 0.3s ease;
}

.nav-link:hover,
.nav-link.router-link-active {
  color: #fff;
  background: rgba(233, 69, 96, 0.3);
}

.logout-btn {
  background: #e94560;
  color: #fff;
  border: none;
  padding: 8px 20px;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.logout-btn:hover {
  background: #ff6b6b;
}

.main-content {
  flex: 1;
  padding-top: 80px;
  padding-bottom: 120px;
}
</style>
