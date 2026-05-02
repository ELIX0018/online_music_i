<template>
  <div class="favorites-page">
    <div class="page-header">
      <h2>❤️ 收藏夹</h2>
      <div class="header-actions">
        <button v-if="favorites.length > 0" @click="playAll" class="play-all-btn">
          ▶ 播放全部
        </button>
      </div>
    </div>
    
    <div v-if="loading" class="loading">
      <p>加载中...</p>
    </div>
    
    <div v-else-if="favorites.length === 0" class="empty">
      <p>暂无收藏</p>
      <p class="hint">去首页发现喜欢的歌曲吧</p>
    </div>
    
    <div v-else class="song-list">
      <div 
        v-for="(song, index) in favorites" 
        :key="song.id" 
        class="song-item"
        :class="{ active: currentSong?.song_id === song.song_id }"
      >
        <div class="song-info" @click="playSong(song, index)">
          <div class="song-cover">
            <img :src="song.pic" :alt="song.song" @error="handleImageError($event)" />
            <div class="play-overlay">
              <span v-if="currentSong?.song_id === song.song_id && isPlaying">⏸</span>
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
            @click="removeFavorite(song)" 
            class="remove-btn"
            :disabled="removingId === song.song_id"
          >
            🗑️
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { usePlayerStore } from '../stores/player'
import api from '../api'

const playerStore = usePlayerStore()
const favorites = ref([])
const loading = ref(false)
const removingId = ref(null)

const currentSong = computed(() => playerStore.currentSong)
const isPlaying = computed(() => playerStore.isPlaying)

const loadFavorites = async () => {
  loading.value = true
  
  try {
    const response = await api.get('/favorites')
    if (response.data.code === 200) {
      favorites.value = response.data.data
    }
  } catch (e) {
    console.error('加载收藏失败:', e)
  } finally {
    loading.value = false
  }
}

const playSong = (song, index) => {
  const normalizedSongs = favorites.value.map(f => ({
    id: f.song_id,
    song: f.song,
    alias: f.alias,
    sing: f.sing,
    pic: f.pic,
    url: f.url
  }))
  
  const normalizedSong = {
    id: song.song_id,
    song: song.song,
    alias: song.alias,
    sing: song.sing,
    pic: song.pic,
    url: song.url
  }
  
  if (currentSong.value?.id === song.song_id && playerStore.playMode === 'favorites') {
    playerStore.togglePlay()
  } else {
    playerStore.setPlaylist(normalizedSongs, 'favorites')
    playerStore.playSong(normalizedSong, index)
  }
}

const playAll = () => {
  if (favorites.value.length > 0) {
    const normalizedSongs = favorites.value.map(f => ({
      id: f.song_id,
      song: f.song,
      alias: f.alias,
      sing: f.sing,
      pic: f.pic,
      url: f.url
    }))
    
    playerStore.setPlaylist(normalizedSongs, 'favorites')
    playerStore.playSong(normalizedSongs[0], 0)
  }
}

const removeFavorite = async (song) => {
  if (removingId.value === song.song_id) return
  
  removingId.value = song.song_id
  
  try {
    await api.delete(`/favorites/${song.song_id}`)
    favorites.value = favorites.value.filter(f => f.song_id !== song.song_id)
    
    if (playerStore.playMode === 'favorites') {
      playerStore.removeFromPlaylist(song.song_id)
    }
  } catch (e) {
    console.error('取消收藏失败:', e)
  } finally {
    removingId.value = null
  }
}

const handleImageError = (e) => {
  e.target.src = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTAwIiBoZWlnaHQ9IjEwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwIiBoZWlnaHQ9IjEwMCIgZmlsbD0iIzMzMyIvPjx0ZXh0IHg9IjUwIiB5PSI1NSIgZm9udC1mYW1pbHk9IkFyaWFsIiBmb250LXNpemU9IjMwIiBmaWxsPSIjNjY2IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBkb21pbmFudC1iYXNlbGluZT0ibWlkZGxlIj7wn5C2PC90ZXh0Pjwvc3ZnPg=='
}

onMounted(() => {
  loadFavorites()
})
</script>

<style scoped>
.favorites-page {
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

.loading, .empty {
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

.remove-btn {
  background: transparent;
  border: none;
  font-size: 20px;
  cursor: pointer;
  padding: 8px;
  border-radius: 50%;
  transition: all 0.3s ease;
}

.remove-btn:hover:not(:disabled) {
  background: rgba(255, 107, 107, 0.2);
  transform: scale(1.1);
}

.remove-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
