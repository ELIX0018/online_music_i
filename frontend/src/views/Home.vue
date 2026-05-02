<template>
  <div class="home-page">
    <div class="page-header">
      <h2>🎵 歌曲列表</h2>
      <div class="header-actions">
        <button v-if="songs.length > 0" @click="playAll" class="play-all-btn">
          ▶ 播放全部
        </button>
      </div>
    </div>
    
    <div v-if="loading" class="loading">
      <p>加载中...</p>
    </div>
    
    <div v-else-if="error" class="error-message">
      <p>{{ error }}</p>
      <button @click="loadSongs" class="retry-btn">重新加载</button>
    </div>
    
    <div v-else-if="songs.length === 0" class="empty">
      <p>暂无歌曲</p>
      <p class="hint">请先在设置中配置 API 地址</p>
    </div>
    
    <div v-else class="song-list">
      <div 
        v-for="(song, index) in songs" 
        :key="song.id" 
        class="song-item"
        :class="{ active: currentSong?.id === song.id }"
      >
        <div class="song-info" @click="playSong(song, index)">
          <div class="song-cover">
            <img :src="song.pic" :alt="song.song" @error="handleImageError($event)" />
            <div class="play-overlay">
              <span v-if="currentSong?.id === song.id && isPlaying">⏸</span>
              <span v-else>▶</span>
            </div>
          </div>
          <div class="song-details">
            <h3 class="song-name">{{ song.song }}</h3>
            <p class="song-album">{{ song.alias }}</p>
            <p class="song-artist">{{ song.sing }}</p>
          </div>
        </div>
        <div class="song-actions">
          <button 
            @click="toggleFavorite(song)" 
            class="favorite-btn"
            :class="{ 'is-favorite': favoriteIds.includes(song.id) }"
            :disabled="favLoadingIds.includes(song.id)"
          >
            {{ favoriteIds.includes(song.id) ? '❤️' : '🤍' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import { usePlayerStore } from '../stores/player'
import api from '../api'

const playerStore = usePlayerStore()
const songs = ref([])
const loading = ref(false)
const error = ref('')
const favoriteIds = ref([])
const favLoadingIds = ref([])

const currentSong = computed(() => playerStore.currentSong)
const isPlaying = computed(() => playerStore.isPlaying)

const loadSongs = async () => {
  loading.value = true
  error.value = ''
  
  try {
    const response = await api.get('/songs')
    if (response.data.code === 200) {
      songs.value = response.data.data
    } else {
      error.value = response.data.msg || '获取歌曲列表失败'
    }
  } catch (e) {
    error.value = e.response?.data?.msg || '网络错误，请稍后重试'
  } finally {
    loading.value = false
  }
}

const loadFavorites = async () => {
  try {
    const response = await api.get('/favorites')
    if (response.data.code === 200) {
      favoriteIds.value = response.data.data.map(f => f.song_id)
    }
  } catch (e) {
    console.error('加载收藏失败:', e)
  }
}

const playSong = (song, index) => {
  if (playerStore.playMode !== 'list' || playerStore.playlist !== songs.value) {
    playerStore.setPlaylist(songs.value, 'list')
  }
  
  if (currentSong.value?.id === song.id) {
    playerStore.togglePlay()
  } else {
    playerStore.playSong(song, index)
  }
}

const playAll = () => {
  if (songs.value.length > 0) {
    playerStore.setPlaylist(songs.value, 'list')
    playerStore.playSong(songs.value[0], 0)
  }
}

const toggleFavorite = async (song) => {
  if (favLoadingIds.value.includes(song.id)) return
  
  const isFav = favoriteIds.value.includes(song.id)
  favLoadingIds.value.push(song.id)
  
  try {
    if (isFav) {
      await api.delete(`/favorites/${song.id}`)
      favoriteIds.value = favoriteIds.value.filter(id => id !== song.id)
    } else {
      await api.post('/favorites', song)
      favoriteIds.value.push(song.id)
    }
  } catch (e) {
    console.error('收藏操作失败:', e)
  } finally {
    favLoadingIds.value = favLoadingIds.value.filter(id => id !== song.id)
  }
}

const handleImageError = (e) => {
  e.target.src = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTAwIiBoZWlnaHQ9IjEwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwIiBoZWlnaHQ9IjEwMCIgZmlsbD0iIzMzMyIvPjx0ZXh0IHg9IjUwIiB5PSI1NSIgZm9udC1mYW1pbHk9IkFyaWFsIiBmb250LXNpemU9IjMwIiBmaWxsPSIjNjY2IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBkb21pbmFudC1iYXNlbGluZT0ibWlkZGxlIj7wn5C2PC90ZXh0Pjwvc3ZnPg=='
}

onMounted(() => {
  loadSongs()
  loadFavorites()
})

watch(playerStore.playlist, (newList) => {
  if (playerStore.playMode === 'list') {
    songs.value = [...newList]
  }
}, { deep: true })
</script>

<style scoped>
.home-page {
  padding: 40px 20px;
  max-width: 1000px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.page-header h2 {
  font-size: 28px;
  color: #fff;
}

.play-all-btn {
  padding: 10px 24px;
  border: none;
  border-radius: 25px;
  background: linear-gradient(45deg, #e94560, #ff6b6b);
  color: #fff;
  font-size: 14px;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.3s ease;
}

.play-all-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 30px rgba(233, 69, 96, 0.4);
}

.loading, .empty, .error-message {
  text-align: center;
  padding: 80px 20px;
  color: rgba(255, 255, 255, 0.6);
}

.loading p, .empty p {
  font-size: 18px;
}

.empty .hint {
  font-size: 14px;
  margin-top: 10px;
  color: rgba(255, 255, 255, 0.4);
}

.error-message p {
  font-size: 16px;
  color: #ff6b6b;
  margin-bottom: 20px;
}

.retry-btn {
  padding: 10px 24px;
  border: none;
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
  cursor: pointer;
  transition: all 0.3s ease;
}

.retry-btn:hover {
  background: rgba(255, 255, 255, 0.2);
}

.song-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.song-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 15px;
  padding: 15px;
  transition: all 0.3s ease;
  cursor: pointer;
}

.song-item:hover {
  background: rgba(255, 255, 255, 0.1);
  transform: translateX(5px);
}

.song-item.active {
  background: rgba(233, 69, 96, 0.2);
  border-left: 3px solid #e94560;
}

.song-info {
  display: flex;
  align-items: center;
  gap: 15px;
  flex: 1;
}

.song-cover {
  position: relative;
  width: 60px;
  height: 60px;
  border-radius: 10px;
  overflow: hidden;
}

.song-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.play-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.3s ease;
  font-size: 20px;
}

.song-item:hover .play-overlay {
  opacity: 1;
}

.song-item.active .play-overlay {
  opacity: 1;
}

.song-details {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.song-name {
  font-size: 16px;
  color: #fff;
  font-weight: 500;
}

.song-album {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.6);
}

.song-artist {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.4);
}

.song-actions {
  display: flex;
  align-items: center;
}

.favorite-btn {
  background: transparent;
  border: none;
  font-size: 22px;
  cursor: pointer;
  padding: 8px;
  border-radius: 50%;
  transition: all 0.3s ease;
}

.favorite-btn:hover:not(:disabled) {
  background: rgba(233, 69, 96, 0.2);
  transform: scale(1.1);
}

.favorite-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.favorite-btn.is-favorite {
  animation: pulse 0.3s ease;
}

@keyframes pulse {
  0% { transform: scale(1); }
  50% { transform: scale(1.3); }
  100% { transform: scale(1); }
}
</style>
