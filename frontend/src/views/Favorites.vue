<template>
  <div class="favorites-page">
    <div class="tab-navigation">
      <button 
        @click="activeTab = 'favorites'" 
        class="tab-btn"
        :class="{ active: activeTab === 'favorites' }"
      >
        ❤️ 收藏夹
      </button>
      <button 
        @click="activeTab = 'history'" 
        class="tab-btn"
        :class="{ active: activeTab === 'history' }"
      >
        📜 听歌历史
      </button>
      <button 
        @click="activeTab = 'ranking'" 
        class="tab-btn"
        :class="{ active: activeTab === 'ranking' }"
      >
        🏆 听歌排行
      </button>
      <button 
        @click="activeTab = 'searchRanking'" 
        class="tab-btn"
        :class="{ active: activeTab === 'searchRanking' }"
      >
        🔍 搜索排行
      </button>
    </div>
    
    <div class="page-header">
      <h2>{{ pageTitle }}</h2>
      <div class="header-actions">
        <button 
          v-if="activeTab === 'favorites' && favorites.length > 0" 
          @click="playAllFavorites" 
          class="play-all-btn"
        >
          ▶ 播放全部
        </button>
        <button 
          v-else-if="activeTab === 'history' && historyList.length > 0" 
          @click="playAllHistory" 
          class="play-all-btn"
        >
          ▶ 播放全部
        </button>
        <button 
          v-else-if="activeTab === 'ranking' && rankingList.length > 0" 
          @click="playAllRanking" 
          class="play-all-btn"
        >
          ▶ 播放全部
        </button>
        <button 
          v-else-if="activeTab === 'searchRanking' && searchRankingList.length > 0" 
          @click="playAllSearchRanking" 
          class="play-all-btn"
        >
          ▶ 播放全部
        </button>
      </div>
    </div>
    
    <div v-if="loading" class="loading">
      <p>加载中...</p>
    </div>
    
    <div v-else-if="currentList.length === 0" class="empty">
      <p>{{ emptyMessage }}</p>
      <p class="hint">{{ emptyHint }}</p>
    </div>
    
    <div v-else class="song-list">
      <div 
        v-for="(song, index) in currentList" 
        :key="getSongId(song)" 
        class="song-item"
        :class="{ active: isCurrentSong(song) }"
      >
        <div class="song-info" @click="playSongFromList(song, index)">
          <div class="song-cover">
            <img :src="song.pic" :alt="song.song" @error="handleImageError($event)" />
            <div class="play-overlay">
              <span v-if="isCurrentSong(song) && isPlaying">⏸</span>
              <span v-else>▶</span>
            </div>
          </div>
          <div class="song-details">
            <h3 class="song-name">{{ song.song }}</h3>
            <p class="song-album">{{ song.alias }}</p>
            <p class="song-artist">{{ song.sing }}</p>
            <span v-if="(activeTab === 'ranking' || activeTab === 'searchRanking') && song.play_count" class="play-count-badge">
              🔊 播放 {{ song.play_count }} 次
            </span>
          </div>
        </div>
        <div class="song-actions">
          <button 
            v-if="activeTab === 'history' || activeTab === 'ranking' || activeTab === 'searchRanking'"
            @click.stop="toggleFavoriteFromSong(song)" 
            class="favorite-btn"
            :class="{ 'is-favorite': isInFavorites(song) }"
            :disabled="favLoadingIds.includes(getSongId(song)) || (song.hash && favLoadingIds.includes(song.hash))"
          >
            {{ isInFavorites(song) ? '❤️' : '🤍' }}
          </button>
          <button 
            @click.stop="openShare(song)" 
            class="share-btn"
          >
            📤
          </button>
          <button 
            v-if="activeTab === 'favorites'"
            @click="removeFavorite(song)" 
            class="remove-btn"
            :disabled="removingId === song.song_id"
          >
            🗑️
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
            <div class="share-url-input">{{ shareSong.url }}</div>
            <button 
              @click="copyUrl" 
              class="share-copy-btn"
              :class="{ 'copied': isCopied }"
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

const playerStore = usePlayerStore()
const activeTab = ref('favorites')
const favorites = ref([])
const historyList = ref([])
const rankingList = ref([])
const searchRankingList = ref([])
const loading = ref(false)
const removingId = ref(null)
const favLoadingIds = ref([])
const favoriteIds = ref([])

const shareSong = ref(null)
const qrCode = ref('')
const qrLoading = ref(false)
const isCopied = ref(false)

const currentSong = computed(() => playerStore.currentSong)
const isPlaying = computed(() => playerStore.isPlaying)

const pageTitle = computed(() => {
  switch (activeTab.value) {
    case 'favorites': return '❤️ 收藏夹'
    case 'history': return '📜 听歌历史'
    case 'ranking': return '🏆 听歌排行'
    case 'searchRanking': return '🔍 搜索排行'
    default: return '收藏夹'
  }
})

const emptyMessage = computed(() => {
  switch (activeTab.value) {
    case 'favorites': return '暂无收藏'
    case 'history': return '暂无听歌历史'
    case 'ranking': return '暂无听歌排行'
    case 'searchRanking': return '暂无搜索排行'
    default: return '暂无数据'
  }
})

const emptyHint = computed(() => {
  switch (activeTab.value) {
    case 'favorites': return '去首页发现喜欢的歌曲吧'
    case 'history': return '快去播放一些歌曲吧'
    case 'ranking': return '快去播放一些歌曲吧'
    case 'searchRanking': return '快去搜索并播放一些歌曲吧'
    default: return ''
  }
})

const currentList = computed(() => {
  switch (activeTab.value) {
    case 'favorites': return favorites.value
    case 'history': return historyList.value
    case 'ranking': return rankingList.value
    case 'searchRanking': return searchRankingList.value
    default: return favorites.value
  }
})

const getSongId = (song) => {
  return song.song_id || song.id
}

const normalizeSong = (song) => {
  return {
    id: song.song_id || song.id,
    song: song.song,
    alias: song.alias,
    sing: song.sing,
    pic: song.pic,
    url: song.url
  }
}

const isCurrentSong = (song) => {
  if (!currentSong.value) return false
  const songId = getSongId(song)
  const songHash = song.song_hash || song.hash
  const currentSongHash = currentSong.value.song_hash || currentSong.value.hash
  return (
    currentSong.value.id === songId || 
    currentSong.value.song_id === songId ||
    (songHash && currentSongHash && songHash === currentSongHash)
  )
}

const isInFavorites = (song) => {
  const songId = getSongId(song)
  const songHash = song.song_hash || song.hash
  return favoriteIds.value.includes(songId) || (songHash && favoriteIds.value.includes(songHash))
}

const loadFavorites = async () => {
  loading.value = true
  
  try {
    const response = await api.get('/favorites')
    if (response.data.code === 200) {
      favorites.value = response.data.data
      favoriteIds.value = response.data.data.map(f => f.song_id)
    }
  } catch (e) {
    console.error('加载收藏失败:', e)
  } finally {
    loading.value = false
  }
}

const loadHistory = async () => {
  try {
    const response = await api.get('/history')
    if (response.data.code === 200) {
      historyList.value = response.data.data
    }
  } catch (e) {
    console.error('加载听歌历史失败:', e)
  }
}

const loadRanking = async () => {
  try {
    const response = await api.get('/ranking')
    if (response.data.code === 200) {
      rankingList.value = response.data.data
    }
  } catch (e) {
    console.error('加载听歌排行失败:', e)
  }
}

const loadSearchRanking = async () => {
  try {
    const response = await api.get('/search/ranking')
    if (response.data.code === 200) {
      searchRankingList.value = response.data.data
    }
  } catch (e) {
    console.error('加载搜索排行失败:', e)
  }
}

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

const playSongFromList = async (song, index) => {
  const songHash = song.song_hash || song.hash
  const isKugouType = song.type === 'kugou' || (songHash && !song.url)
  
  if (isKugouType && songHash && !song.url) {
    const songInfo = await getPlayUrlForKugou(songHash)
    if (songInfo) {
      song.url = songInfo.url
      song.song = songInfo.song || song.song
      song.alias = songInfo.alias || song.alias
      song.sing = songInfo.sing || song.sing
      song.pic = songInfo.pic || song.pic
    }
  }
  
  if (!song.url) {
    console.error('无法获取播放链接')
    return
  }
  
  const normalizedList = currentList.value.map(normalizeSong)
  const normalizedSong = normalizeSong(song)
  
  if (isCurrentSong(song)) {
    playerStore.togglePlay()
  } else {
    playerStore.setPlaylist(normalizedList, activeTab.value)
    playerStore.playSong(normalizedSong, index)
  }
}

const playAllFavorites = () => {
  if (favorites.value.length > 0) {
    const normalizedList = favorites.value.map(normalizeSong)
    playerStore.setPlaylist(normalizedList, 'favorites')
    playerStore.playSong(normalizedList[0], 0)
  }
}

const playAllHistory = () => {
  if (historyList.value.length > 0) {
    const normalizedList = historyList.value.map(normalizeSong)
    playerStore.setPlaylist(normalizedList, 'history')
    playerStore.playSong(normalizedList[0], 0)
  }
}

const playAllRanking = () => {
  if (rankingList.value.length > 0) {
    const normalizedList = rankingList.value.map(normalizeSong)
    playerStore.setPlaylist(normalizedList, 'ranking')
    playerStore.playSong(normalizedList[0], 0)
  }
}

const playAllSearchRanking = async () => {
  if (searchRankingList.value.length > 0) {
    const firstSong = searchRankingList.value[0]
    const songHash = firstSong.song_hash || firstSong.hash
    
    if (songHash && !firstSong.url) {
      const songInfo = await getPlayUrlForKugou(songHash)
      if (songInfo) {
        firstSong.url = songInfo.url
        firstSong.song = songInfo.song || firstSong.song
        firstSong.alias = songInfo.alias || firstSong.alias
        firstSong.sing = songInfo.sing || firstSong.sing
        firstSong.pic = songInfo.pic || firstSong.pic
      }
    }
    
    if (!firstSong.url) {
      console.error('无法获取播放链接')
      return
    }
    
    const normalizedList = searchRankingList.value.map(normalizeSong)
    playerStore.setPlaylist(normalizedList, 'searchRanking')
    playerStore.playSong(normalizedList[0], 0)
  }
}

const removeFavorite = async (song) => {
  if (removingId.value === song.song_id) return
  
  removingId.value = song.song_id
  
  try {
    await api.delete(`/favorites/${song.song_id}`)
    favorites.value = favorites.value.filter(f => f.song_id !== song.song_id)
    favoriteIds.value = favoriteIds.value.filter(id => id !== song.song_id)
    
    if (playerStore.playMode === 'favorites') {
      playerStore.removeFromPlaylist(song.song_id)
    }
  } catch (e) {
    console.error('取消收藏失败:', e)
  } finally {
    removingId.value = null
  }
}

const toggleFavoriteFromSong = async (song) => {
  const songId = getSongId(song)
  const songHash = song.song_hash || song.hash
  const idOrHash = songHash || songId
  
  if (favLoadingIds.value.includes(idOrHash)) return
  
  const isFav = favoriteIds.value.includes(songId) || (songHash && favoriteIds.value.includes(songHash))
  favLoadingIds.value.push(idOrHash)
  
  try {
    if (isFav) {
      await api.delete(`/favorites/${idOrHash}`)
      favoriteIds.value = favoriteIds.value.filter(id => id !== songId && id !== songHash)
      favorites.value = favorites.value.filter(f => f.song_id !== songId && f.song_id !== songHash)
    } else {
      const favSong = {
        id: idOrHash,
        song: song.song,
        alias: song.alias,
        sing: song.sing,
        pic: song.pic,
        url: song.url
      }
      await api.post('/favorites', favSong)
      favoriteIds.value.push(idOrHash)
    }
  } catch (e) {
    console.error('收藏操作失败:', e)
  } finally {
    favLoadingIds.value = favLoadingIds.value.filter(id => id !== idOrHash)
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
  
  try {
    const response = await api.post('/share/qrcode', { url: song.url })
    if (response.data.code === 200) {
      qrCode.value = response.data.data.qrcode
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
  if (!shareSong.value) return
  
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
  switch (activeTab.value) {
    case 'favorites':
      loadFavorites()
      break
    case 'history':
      loadHistory()
      break
    case 'ranking':
      loadRanking()
      break
    case 'searchRanking':
      loadSearchRanking()
      break
  }
}

watch(activeTab, () => {
  loadDataForTab()
})

onMounted(() => {
  loadFavorites()
  loadHistory()
  loadRanking()
  loadSearchRanking()
})
</script>

<style scoped>
.favorites-page {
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

.loading, .empty {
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

.play-count-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 2px 8px;
  background: var(--accent-light);
  border-radius: 12px;
  font-size: 11px;
  color: var(--accent-primary);
  margin-top: 3px;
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
  background: var(--accent-light);
  transform: scale(1.1);
}

.remove-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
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

.share-copy-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 5px 15px rgba(233, 69, 96, 0.3);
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
