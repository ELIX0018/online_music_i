<template>
  <div class="home-page">
    <div class="tab-navigation">
      <button 
        @click="activeTab = 'standard'" 
        class="tab-btn"
        :class="{ active: activeTab === 'standard' }"
      >
        🎵 标准列表
      </button>
      <button 
        @click="activeTab = 'kugou'" 
        class="tab-btn"
        :class="{ active: activeTab === 'kugou' }"
      >
        🎧 酷狗列表
      </button>
    </div>
    
    <div class="page-header">
      <h2>{{ pageTitle }}</h2>
      <div class="header-actions">
        <button v-if="currentList.length > 0" @click="playAll" class="play-all-btn">
          ▶ 播放全部
        </button>
      </div>
    </div>
    
    <CommentBanner />
    
    <div v-if="loading" class="loading">
      <p>加载中...</p>
    </div>
    
    <div v-else-if="error" class="error-message">
      <p>{{ error }}</p>
      <button @click="loadSongs" class="retry-btn">重新加载</button>
    </div>
    
    <div v-else-if="currentList.length === 0" class="empty">
      <p>暂无歌曲</p>
      <p class="hint">{{ activeTab === 'kugou' ? '请先在设置中配置酷狗格式的API地址' : '请先在设置中配置API地址' }}</p>
    </div>
    
    <div v-else class="song-list">
      <div 
        v-for="(song, index) in currentList" 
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
            <span v-if="song.type === 'kugou'" class="kugou-badge">
              🔗 需获取播放链接
            </span>
          </div>
        </div>
        <div class="song-actions">
          <button 
            @click.stop="openShare(song)" 
            class="share-btn"
          >
            📤
          </button>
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
    
    <div v-if="shareSong" class="share-modal-overlay" @click.self="closeShare">
      <div class="share-modal">
        <div class="share-modal-header">
          <h3>分享歌曲</h3>
          <button @click="closeShare" class="share-modal-close">✕</button>
        </div>
        
        <div class="share-song-info">
          <div class="share-song-cover">
            <img :src="shareSong.pic" :alt="shareSong.song" @error="handleImageError($event)" />
          </div>
          <div class="share-song-details">
            <p class="share-song-name">{{ shareSong.song }}</p>
            <p class="share-song-artist">{{ shareSong.sing }}</p>
          </div>
        </div>
        
        <div class="share-section">
          <h4>音乐链接</h4>
          <div class="share-url-container">
            <div class="share-url-input">{{ shareSong.url || '暂无可分享链接' }}</div>
            <button 
              @click="copyUrl" 
              class="share-copy-btn"
              :class="{ 'copied': isCopied }"
              :disabled="!shareSong.url"
            >
              {{ isCopied ? '已复制' : '复制' }}
            </button>
          </div>
        </div>
        
        <div class="share-section">
          <h4>二维码</h4>
          <div class="share-qr-container">
            <div v-if="qrLoading" class="share-qr-loading">生成中...</div>
            <img v-else-if="qrCode" :src="qrCode" alt="二维码" class="share-qr-image" />
            <div v-else class="share-qr-loading">二维码生成失败</div>
            <p class="share-qr-hint">扫码即可播放这首歌曲</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import { usePlayerStore } from '../stores/player'
import api from '../api'
import CommentBanner from '../components/CommentBanner.vue'

const playerStore = usePlayerStore()
const activeTab = ref('standard')
const standardSongs = ref([])
const kugouSongs = ref([])
const loading = ref(false)
const error = ref('')
const favoriteIds = ref([])
const favLoadingIds = ref([])

const shareSong = ref(null)
const qrCode = ref('')
const qrLoading = ref(false)
const isCopied = ref(false)

const currentSong = computed(() => playerStore.currentSong)
const isPlaying = computed(() => playerStore.isPlaying)

const pageTitle = computed(() => {
  switch (activeTab.value) {
    case 'kugou': return '🎧 酷狗音乐列表'
    default: return '🎵 标准歌曲列表'
  }
})

const currentList = computed(() => {
  switch (activeTab.value) {
    case 'kugou': return kugouSongs.value
    default: return standardSongs.value
  }
})

const getPlayUrlForKugou = async (hash) => {
  if (!hash) return null
  try {
    const response = await api.get(`/song/play/${hash}`)
    if (response.data.code === 200) {
      return response.data.data
    }
  } catch (e) {
    console.error('获取酷狗播放链接失败:', e)
  }
  return null
}

const loadSongs = async () => {
  loading.value = true
  error.value = ''
  
  try {
    const response = await api.get('/songs')
    if (response.data.code === 200) {
      const apiType = response.data.api_type
      const songs = response.data.data
      
      if (apiType === 'kugou') {
        kugouSongs.value = songs
        standardSongs.value = []
      } else {
        standardSongs.value = songs
        kugouSongs.value = songs.filter(s => s.type !== 'kugou')
        const kugouFromList = songs.filter(s => s.type === 'kugou')
        if (kugouFromList.length > 0) {
          kugouSongs.value = kugouFromList
        }
      }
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

const playSong = async (song, index) => {
  if (song.type === 'kugou' && song.hash && !song.url) {
    const songInfo = await getPlayUrlForKugou(song.hash)
    if (songInfo) {
      song.url = songInfo.url
      song.song = songInfo.song || song.song
      song.alias = songInfo.alias || song.alias
      song.sing = songInfo.sing || song.sing
      song.pic = songInfo.pic || song.pic
    }
  }
  
  if (!song.url) {
    error.value = '无法获取播放链接，请稍后重试'
    return
  }
  
  if (playerStore.playMode !== 'list' || playerStore.playlist !== currentList.value) {
    playerStore.setPlaylist(currentList.value, 'list')
  }
  
  if (currentSong.value?.id === song.id) {
    playerStore.togglePlay()
  } else {
    playerStore.playSong(song, index)
  }
}

const playAll = async () => {
  if (currentList.value.length > 0) {
    const firstSong = currentList.value[0]
    
    if (firstSong.type === 'kugou' && firstSong.hash && !firstSong.url) {
      const songInfo = await getPlayUrlForKugou(firstSong.hash)
      if (songInfo) {
        firstSong.url = songInfo.url
        firstSong.song = songInfo.song || firstSong.song
        firstSong.alias = songInfo.alias || firstSong.alias
        firstSong.sing = songInfo.sing || firstSong.sing
        firstSong.pic = songInfo.pic || firstSong.pic
      }
    }
    
    if (!firstSong.url) {
      error.value = '无法获取播放链接，请稍后重试'
      return
    }
    
    playerStore.setPlaylist(currentList.value, 'list')
    playerStore.playSong(firstSong, 0)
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

const openShare = async (song) => {
  shareSong.value = song
  qrCode.value = ''
  qrLoading.value = true
  isCopied.value = false
  
  if (song.type === 'kugou' && song.hash && !song.url) {
    const songInfo = await getPlayUrlForKugou(song.hash)
    if (songInfo) {
      shareSong.value = { ...song, ...songInfo }
    }
  }
  
  try {
    if (shareSong.value.url) {
      const response = await api.post('/share/qrcode', { url: shareSong.value.url })
      if (response.data.code === 200) {
        qrCode.value = response.data.data.qrcode
      }
    }
  } catch (e) {
    console.error('生成二维码失败:', e)
  } finally {
    qrLoading.value = false
  }
}

const closeShare = () => {
  shareSong.value = null
  qrCode.value = ''
  isCopied.value = false
}

const copyUrl = async () => {
  if (!shareSong.value?.url) return
  
  try {
    await navigator.clipboard.writeText(shareSong.value.url)
    isCopied.value = true
    setTimeout(() => {
      isCopied.value = false
    }, 2000)
  } catch (e) {
    console.error('复制失败:', e)
    const textArea = document.createElement('textarea')
    textArea.value = shareSong.value.url
    document.body.appendChild(textArea)
    textArea.select()
    document.execCommand('copy')
    document.body.removeChild(textArea)
    isCopied.value = true
    setTimeout(() => {
      isCopied.value = false
    }, 2000)
  }
}

const loadDataForTab = () => {
  if (activeTab.value === 'kugou' && kugouSongs.value.length === 0) {
    loadSongs()
  } else if (activeTab.value === 'standard' && standardSongs.value.length === 0) {
    loadSongs()
  }
}

watch(activeTab, () => {
  loadDataForTab()
})

onMounted(() => {
  loadSongs()
  loadFavorites()
})

watch(playerStore.playlist, (newList) => {
  if (playerStore.playMode === 'list') {
    if (activeTab.value === 'kugou') {
      kugouSongs.value = [...newList]
    } else {
      standardSongs.value = [...newList]
    }
  }
}, { deep: true })
</script>

<style scoped>
.home-page {
  padding: 40px 20px;
  max-width: 1000px;
  margin: 0 auto;
}

.tab-navigation {
  display: flex;
  gap: 10px;
  margin-bottom: 30px;
  background: var(--bg-card);
  padding: 8px;
  border-radius: 15px;
}

.tab-btn {
  flex: 1;
  padding: 12px 20px;
  border: none;
  border-radius: 10px;
  background: transparent;
  color: var(--text-secondary);
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.tab-btn:hover:not(.active) {
  background: var(--bg-card-hover);
}

.tab-btn.active {
  background: var(--accent-gradient);
  color: #fff;
  box-shadow: 0 4px 15px rgba(233, 69, 96, 0.3);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.page-header h2 {
  font-size: 28px;
  color: var(--text-primary);
}

.play-all-btn {
  padding: 10px 24px;
  border: none;
  border-radius: 25px;
  background: var(--accent-gradient);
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
  color: var(--text-muted);
}

.loading p, .empty p {
  font-size: 18px;
}

.empty .hint {
  font-size: 14px;
  margin-top: 10px;
  color: var(--text-muted-light);
}

.error-message p {
  font-size: 16px;
  color: var(--accent-secondary);
  margin-bottom: 20px;
}

.retry-btn {
  padding: 10px 24px;
  border: none;
  border-radius: 10px;
  background: var(--bg-card);
  color: var(--text-primary);
  cursor: pointer;
  transition: all 0.3s ease;
}

.retry-btn:hover {
  background: var(--bg-card-hover);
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
  background: var(--bg-card);
  border-radius: 15px;
  padding: 15px;
  transition: all 0.3s ease;
  cursor: pointer;
  border: 1px solid transparent;
}

.song-item:hover {
  background: var(--bg-card-hover);
  transform: translateX(5px);
  border-color: var(--border-color);
}

.song-item.active {
  background: var(--accent-light);
  border-left: 3px solid var(--accent-primary);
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
  color: var(--text-primary);
  font-weight: 500;
}

.song-album {
  font-size: 13px;
  color: var(--text-muted);
}

.song-artist {
  font-size: 12px;
  color: var(--text-muted-light);
}

.kugou-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 2px 8px;
  background: var(--accent-light);
  border-radius: 12px;
  font-size: 11px;
  color: var(--accent-primary);
  margin-top: 3px;
  width: fit-content;
}

.song-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.share-btn {
  background: transparent;
  border: none;
  font-size: 20px;
  cursor: pointer;
  padding: 8px;
  border-radius: 50%;
  transition: all 0.3s ease;
}

.share-btn:hover:not(:disabled) {
  background: var(--accent-light);
  transform: scale(1.1);
}

.share-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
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
  background: var(--accent-light);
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

.share-modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: var(--bg-overlay);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 20px;
}

.share-modal {
  background: var(--bg-card);
  backdrop-filter: blur(20px);
  border-radius: 20px;
  padding: 30px;
  max-width: 400px;
  width: 100%;
  max-height: 90vh;
  overflow-y: auto;
}

.share-modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.share-modal-header h3 {
  font-size: 20px;
  color: var(--text-primary);
}

.share-modal-close {
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: var(--text-muted);
  padding: 5px;
  line-height: 1;
  transition: color 0.3s ease;
}

.share-modal-close:hover {
  color: var(--text-primary);
}

.share-song-info {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  background: var(--bg-card-hover);
  border-radius: 12px;
  margin-bottom: 20px;
}

.share-song-cover {
  width: 80px;
  height: 80px;
  border-radius: 10px;
  overflow: hidden;
  flex-shrink: 0;
}

.share-song-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.share-song-details {
  display: flex;
  flex-direction: column;
  gap: 5px;
  overflow: hidden;
}

.share-song-name {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.share-song-artist {
  font-size: 13px;
  color: var(--text-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.share-section {
  margin-bottom: 20px;
}

.share-section h4 {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 10px;
  font-weight: 500;
}

.share-url-container {
  display: flex;
  gap: 10px;
}

.share-url-input {
  flex: 1;
  padding: 12px 15px;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  background: var(--input-bg);
  color: var(--text-primary);
  font-size: 13px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.share-copy-btn {
  padding: 12px 20px;
  border: none;
  border-radius: 10px;
  background: var(--accent-gradient);
  color: #fff;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.3s ease;
  white-space: nowrap;
}

.share-copy-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 5px 15px rgba(233, 69, 96, 0.3);
}

.share-copy-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.share-copy-btn.copied {
  background: linear-gradient(45deg, #4ade80, #22c55e);
}

.share-qr-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px;
  background: var(--bg-card-hover);
  border-radius: 12px;
}

.share-qr-loading {
  color: var(--text-muted);
  font-size: 14px;
}

.share-qr-image {
  width: 200px;
  height: 200px;
  border-radius: 10px;
  background: #fff;
  padding: 10px;
}

.share-qr-hint {
  margin-top: 10px;
  font-size: 12px;
  color: var(--text-muted-light);
  text-align: center;
}

@media (max-width: 600px) {
  .tab-navigation {
    flex-direction: column;
  }
  
  .share-modal {
    padding: 20px;
  }
  
  .share-song-info {
    flex-direction: column;
    text-align: center;
  }
  
  .share-url-container {
    flex-direction: column;
  }
}
</style>
