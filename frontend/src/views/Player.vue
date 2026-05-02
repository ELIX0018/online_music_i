<template>
  <div class="player-page">
    <div class="player-container" v-if="currentSong">
      <div class="player-background" :style="{ backgroundImage: `url(${currentSong.pic})` }"></div>
      
      <div class="player-content">
        <div class="cover-section">
          <div class="cover-wrapper" :class="{ 'rotating': isPlaying }">
            <img :src="currentSong.pic" :alt="currentSong.song" @error="handleImageError($event)" />
          </div>
        </div>
        
        <div class="song-info-section">
          <h2 class="song-name">{{ currentSong.song }}</h2>
          <p class="song-artist">{{ currentSong.sing }}</p>
          <p class="song-album">{{ currentSong.alias }}</p>
        </div>
        
        <div class="lyrics-section" :class="{ 'has-lyrics': lyrics.length > 0 }">
          <div class="lyrics-container" ref="lyricsContainer">
            <div v-if="lyricsLoading" class="lyrics-loading">
              <p>歌词加载中...</p>
            </div>
            <div v-else-if="lyrics.length === 0" class="no-lyrics">
              <p>暂无歌词</p>
            </div>
            <div v-else class="lyrics-list">
              <div 
                v-for="(line, index) in displayLyrics" 
                :key="index" 
                class="lyric-line"
                :class="{ 
                  'current': index === currentDisplayIndex,
                  'prev': index === currentDisplayIndex - 1,
                  'next': index === currentDisplayIndex + 1
                }"
              >
                {{ line.text || '...' }}
              </div>
            </div>
          </div>
        </div>
        
        <div class="controls-section">
          <div class="progress-container">
            <span class="time">{{ formatTime(currentTime) }}</span>
            <div class="progress-bar" @click="seekTo">
              <div class="progress-fill" :style="{ width: progressPercent + '%' }"></div>
              <div class="progress-thumb" :style="{ left: progressPercent + '%' }"></div>
            </div>
            <span class="time">{{ formatTime(duration) }}</span>
          </div>
          
          <div class="play-controls">
            <button @click="playPrev" class="control-btn" :disabled="!hasPrev">⏮</button>
            <button @click="togglePlay" class="control-btn play-btn">
              {{ isPlaying ? '⏸' : '▶' }}
            </button>
            <button @click="playNext" class="control-btn" :disabled="!hasNext">⏭</button>
          </div>
          
          <div class="extra-controls">
            <button @click="toggleLoopMode" class="control-btn small">
              {{ loopIcon }}
            </button>
            <div class="volume-control">
              <span class="volume-icon">🔊</span>
              <input 
                type="range" 
                min="0" 
                max="1" 
                step="0.01" 
                v-model="volume"
                class="volume-slider"
              />
            </div>
          </div>
        </div>
        
        <CommentSection :song="currentSong" />
      </div>
    </div>
    
    <div v-else class="no-song-page">
      <div class="no-song-content">
        <div class="no-song-icon">🎵</div>
        <h2>暂无播放歌曲</h2>
        <p>请先在首页选择一首歌曲播放</p>
        <button @click="goHome" class="go-home-btn">返回首页</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { usePlayerStore } from '../stores/player'
import { useRouter } from 'vue-router'
import CommentSection from '../components/CommentSection.vue'

const router = useRouter()
const playerStore = usePlayerStore()
const lyricsContainer = ref(null)

const currentSong = computed(() => playerStore.currentSong)
const isPlaying = computed(() => playerStore.isPlaying)
const hasNext = computed(() => playerStore.hasNext)
const hasPrev = computed(() => playerStore.hasPrev)
const loopMode = computed(() => playerStore.loopMode)
const volume = computed({
  get: () => playerStore.volume,
  set: (val) => playerStore.setVolume(val)
})
const currentTime = computed(() => playerStore.currentTime)
const duration = computed(() => playerStore.duration)
const lyrics = computed(() => playerStore.lyrics)
const currentLyric = computed(() => playerStore.currentLyric)
const currentLyricIndex = computed(() => playerStore.currentLyricIndex)
const lyricsLoading = computed(() => playerStore.lyricsLoading)

const progressPercent = computed(() => {
  if (duration.value === 0) return 0
  return (currentTime.value / duration.value) * 100
})

const loopIcon = computed(() => {
  switch (loopMode.value) {
    case 'single':
      return '🔂'
    case 'all':
      return '🔁'
    default:
      return '➡️'
  }
})

const displayLyrics = computed(() => {
  if (lyrics.value.length === 0) return []
  
  const currentIndex = currentLyricIndex.value
  const result = []
  
  for (let i = currentIndex - 2; i <= currentIndex + 2; i++) {
    if (i >= 0 && i < lyrics.value.length) {
      result.push(lyrics.value[i])
    } else if (i < 0) {
      result.push({ time: 0, text: '' })
    }
  }
  
  return result
})

const currentDisplayIndex = computed(() => {
  const currentIndex = currentLyricIndex.value
  if (currentIndex >= 0) {
    return Math.min(2, currentIndex)
  }
  return -1
})

const formatTime = (seconds) => {
  if (!seconds || isNaN(seconds)) return '0:00'
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  return `${mins}:${secs.toString().padStart(2, '0')}`
}

const togglePlay = () => {
  playerStore.togglePlay()
}

const playNext = () => {
  playerStore.playNext()
}

const playPrev = () => {
  playerStore.playPrev()
}

const toggleLoopMode = () => {
  playerStore.toggleLoopMode()
}

const seekTo = (e) => {
  const audio = document.querySelector('audio')
  if (!audio || duration.value === 0) return
  
  const rect = e.currentTarget.getBoundingClientRect()
  const percent = (e.clientX - rect.left) / rect.width
  const time = percent * duration.value
  
  audio.currentTime = time
  playerStore.setCurrentTime(time)
}

const goHome = () => {
  router.push('/')
}

const handleImageError = (e) => {
  e.target.src = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTAwIiBoZWlnaHQ9IjEwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwIiBoZWlnaHQ9IjEwMCIgZmlsbD0iIzMzMyIvPjx0ZXh0IHg9IjUwIiB5PSI1NSIgZm9udC1mYW1pbHk9IkFyaWFsIiBmb250LXNpemU9IjMwIiBmaWxsPSIjNjY2IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBkb21pbmFudC1iYXNlbGluZT0ibWlkZGxlIj7wn5C2PC90ZXh0Pjwvc3ZnPg=='
}

watch(currentLyricIndex, () => {
  nextTick(() => {
    if (lyricsContainer.value) {
      const currentLine = lyricsContainer.value.querySelector('.lyric-line.current')
      if (currentLine) {
        currentLine.scrollIntoView({ behavior: 'smooth', block: 'center' })
      }
    }
  })
})
</script>

<style scoped>
.player-page {
  min-height: calc(100vh - 80px - 120px);
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
  padding: 20px 0;
}

.player-container {
  width: 100%;
  max-width: 600px;
  padding: 0 20px;
  position: relative;
  z-index: 1;
}

.player-background {
  display: none;
}

.player-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0;
}

.cover-section {
  position: relative;
  margin-bottom: 12px;
  flex-shrink: 0;
}

.cover-wrapper {
  width: 160px;
  height: 160px;
  border-radius: 50%;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
  border: 4px solid var(--bg-card);
  position: relative;
}

.cover-wrapper img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.cover-wrapper.rotating {
  animation: rotate 20s linear infinite;
}

@keyframes rotate {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

.song-info-section {
  text-align: center;
  margin-bottom: 10px;
  flex-shrink: 0;
}

.song-name {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 4px;
  text-shadow: none;
}

.song-artist {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 2px;
}

.song-album {
  font-size: 12px;
  color: var(--text-muted);
}

.lyrics-section {
  width: 100%;
  max-width: 500px;
  height: 120px;
  overflow: hidden;
  position: relative;
  margin-bottom: 12px;
  flex-shrink: 0;
  background: var(--bg-card);
  border-radius: 10px;
  border: 1px solid var(--border-color);
  backdrop-filter: blur(10px);
}

.lyrics-container {
  height: 100%;
  overflow-y: auto;
  scrollbar-width: none;
  -ms-overflow-style: none;
}

.lyrics-container::-webkit-scrollbar {
  display: none;
}

.lyrics-loading,
.no-lyrics {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: var(--text-muted);
  font-size: 15px;
}

.lyrics-list {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 8px 0;
  gap: 8px;
}

.lyric-line {
  font-size: 16px;
  text-align: center;
  transition: all 0.3s ease;
  padding: 4px 12px;
  border-radius: 6px;
  min-height: 28px;
  line-height: 1.4;
}

.lyric-line.prev,
.lyric-line.next {
  font-size: 13px;
  color: var(--text-muted);
  opacity: 0.5;
}

.lyric-line.current {
  font-size: 18px;
  font-weight: 600;
  color: var(--accent-primary);
  background: var(--accent-light);
  text-shadow: none;
}

.controls-section {
  width: 100%;
  max-width: 500px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  flex-shrink: 0;
}

.progress-container {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
}

.time {
  font-size: 13px;
  color: var(--text-muted);
  min-width: 45px;
  text-align: center;
}

.progress-bar {
  flex: 1;
  height: 6px;
  background: var(--border-color);
  border-radius: 3px;
  position: relative;
  cursor: pointer;
  transition: height 0.2s ease;
}

.progress-bar:hover {
  height: 8px;
}

.progress-fill {
  height: 100%;
  background: var(--accent-gradient);
  border-radius: 3px;
  position: relative;
}

.progress-thumb {
  width: 14px;
  height: 14px;
  background: var(--text-primary);
  border-radius: 50%;
  position: absolute;
  top: 50%;
  transform: translate(-50%, -50%);
  opacity: 0;
  transition: opacity 0.2s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
}

.progress-bar:hover .progress-thumb {
  opacity: 1;
}

.play-controls {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 30px;
}

.control-btn {
  background: transparent;
  border: none;
  color: var(--text-primary);
  font-size: 24px;
  cursor: pointer;
  padding: 12px;
  border-radius: 50%;
  transition: all 0.3s ease;
  opacity: 0.8;
}

.control-btn:hover:not(:disabled) {
  opacity: 1;
  background: var(--bg-card-hover);
  transform: scale(1.1);
}

.control-btn:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}

.play-btn {
  font-size: 36px;
  background: var(--accent-gradient);
  width: 80px;
  height: 80px;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 1;
  box-shadow: 0 8px 30px rgba(233, 69, 96, 0.4);
}

.play-btn:hover {
  transform: scale(1.08);
  box-shadow: 0 12px 40px rgba(233, 69, 96, 0.5);
}

.extra-controls {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
}

.control-btn.small {
  font-size: 20px;
  padding: 8px;
}

.volume-control {
  display: flex;
  align-items: center;
  gap: 8px;
}

.volume-icon {
  font-size: 18px;
}

.volume-slider {
  width: 80px;
  height: 4px;
  -webkit-appearance: none;
  background: var(--border-color);
  border-radius: 2px;
  outline: none;
}

.volume-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 12px;
  height: 12px;
  background: var(--accent-primary);
  border-radius: 50%;
  cursor: pointer;
  transition: transform 0.2s ease;
}

.volume-slider::-webkit-slider-thumb:hover {
  transform: scale(1.2);
}

.volume-slider::-moz-range-thumb {
  width: 12px;
  height: 12px;
  background: var(--accent-primary);
  border-radius: 50%;
  cursor: pointer;
  border: none;
}

.no-song-page {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: calc(100vh - 80px - 120px);
}

.no-song-content {
  text-align: center;
  padding: 40px;
}

.no-song-icon {
  font-size: 80px;
  margin-bottom: 20px;
  opacity: 0.5;
}

.no-song-content h2 {
  font-size: 24px;
  color: var(--text-secondary);
  margin-bottom: 12px;
}

.no-song-content p {
  font-size: 16px;
  color: var(--text-muted);
  margin-bottom: 30px;
}

.go-home-btn {
  padding: 12px 30px;
  border: none;
  border-radius: 25px;
  background: var(--accent-gradient);
  color: #fff;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.go-home-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 30px rgba(233, 69, 96, 0.4);
}

@media (max-width: 768px) {
  .player-page {
    padding: 10px 0;
  }
  
  .player-container {
    max-width: 100%;
  }
  
  .cover-wrapper {
    width: 130px;
    height: 130px;
    border-width: 3px;
  }
  
  .cover-section {
    margin-bottom: 10px;
  }
  
  .song-name {
    font-size: 17px;
  }
  
  .song-artist {
    font-size: 13px;
  }
  
  .song-album {
    font-size: 11px;
  }
  
  .lyrics-section {
    height: 110px;
    margin-bottom: 10px;
  }
  
  .lyrics-list {
    padding: 6px 0;
    gap: 6px;
  }
  
  .lyric-line {
    font-size: 14px;
    padding: 3px 10px;
  }
  
  .lyric-line.current {
    font-size: 16px;
  }
  
  .lyric-line.prev,
  .lyric-line.next {
    font-size: 12px;
  }
  
  .controls-section {
    gap: 10px;
  }
  
  .play-btn {
    width: 56px;
    height: 56px;
    font-size: 26px;
  }
  
  .extra-controls {
    flex-direction: column;
    gap: 10px;
  }
}
</style>
