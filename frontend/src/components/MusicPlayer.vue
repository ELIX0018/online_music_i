<template>
  <div class="music-player" :class="{ 'has-song': currentSong }">
    <div class="player-container">
      <div class="player-left">
        <div v-if="currentSong" class="song-info-mini" @click="goToPlayerPage">
          <div class="mini-cover">
            <img :src="currentSong.pic" :alt="currentSong.song" @error="handleImageError($event)" />
          </div>
          <div class="mini-details">
            <p class="mini-name">{{ currentSong.song }}</p>
            <p class="mini-artist">{{ currentSong.sing }}</p>
          </div>
        </div>
        <div v-else class="no-song">
          <span>🎵 选择一首歌曲播放</span>
        </div>
      </div>
      
      <div class="player-center">
        <div class="controls">
          <button @click="playPrev" class="control-btn" :disabled="!hasPrev">⏮</button>
          <button @click="togglePlay" class="control-btn play-btn">
            {{ isPlaying ? '⏸' : '▶' }}
          </button>
          <button @click="playNext" class="control-btn" :disabled="!hasNext">⏭</button>
        </div>
        
        <div class="progress-container">
          <span class="time">{{ formatTime(currentTime) }}</span>
          <div class="progress-bar" @click="seekTo">
            <div class="progress-fill" :style="{ width: progressPercent + '%' }"></div>
            <div class="progress-thumb" :style="{ left: progressPercent + '%' }"></div>
          </div>
          <span class="time">{{ formatTime(duration) }}</span>
        </div>
      </div>
      
      <div class="player-right">
        <div class="mode-info">
          <span class="mode-label">播放源:</span>
          <span class="mode-value">{{ playModeLabel }}</span>
        </div>
        
        <button @click="toggleLoopMode" class="loop-btn">
          {{ loopIcon }}
        </button>
        
        <div class="volume-container">
          <button class="volume-btn">🔊</button>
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
    
    <audio 
      ref="audioRef"
      :src="currentSong?.url"
      @timeupdate="onTimeUpdate"
      @loadedmetadata="onLoadedMetadata"
      @ended="onEnded"
      @play="onPlay"
      @pause="onPause"
      :volume="volume"
      preload="metadata"
    />
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { usePlayerStore } from '../stores/player'
import { useRouter } from 'vue-router'

const router = useRouter()
const playerStore = usePlayerStore()
const audioRef = ref(null)

const currentSong = computed(() => playerStore.currentSong)
const isPlaying = computed(() => playerStore.isPlaying)
const hasNext = computed(() => playerStore.hasNext)
const hasPrev = computed(() => playerStore.hasPrev)
const playMode = computed(() => playerStore.playMode)
const loopMode = computed(() => playerStore.loopMode)
const volume = computed({
  get: () => playerStore.volume,
  set: (val) => playerStore.setVolume(val)
})

const currentTime = ref(0)
const duration = ref(0)

const progressPercent = computed(() => {
  if (duration.value === 0) return 0
  return (currentTime.value / duration.value) * 100
})

const playModeLabel = computed(() => {
  return playMode.value === 'favorites' ? '收藏夹' : '播放列表'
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

const formatTime = (seconds) => {
  if (!seconds || isNaN(seconds)) return '0:00'
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  return `${mins}:${secs.toString().padStart(2, '0')}`
}

const goToPlayerPage = () => {
  if (currentSong.value) {
    router.push('/player')
  }
}

const togglePlay = () => {
  if (!currentSong.value) return
  
  if (isPlaying.value) {
    audioRef.value?.pause()
  } else {
    audioRef.value?.play()
  }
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
  if (!audioRef.value || duration.value === 0) return
  
  const rect = e.currentTarget.getBoundingClientRect()
  const percent = (e.clientX - rect.left) / rect.width
  const time = percent * duration.value
  
  audioRef.value.currentTime = time
  currentTime.value = time
}

const onTimeUpdate = () => {
  if (audioRef.value) {
    currentTime.value = audioRef.value.currentTime
    playerStore.setCurrentTime(audioRef.value.currentTime)
  }
}

const onLoadedMetadata = () => {
  if (audioRef.value) {
    duration.value = audioRef.value.duration
    playerStore.setDuration(audioRef.value.duration)
  }
}

const onEnded = () => {
  if (loopMode.value === 'single') {
    audioRef.value.currentTime = 0
    audioRef.value.play()
  } else if (loopMode.value === 'all' || hasNext.value) {
    playNext()
  } else {
    playerStore.isPlaying = false
  }
}

const onPlay = () => {
  playerStore.isPlaying = true
}

const onPause = () => {
  playerStore.isPlaying = false
}

const handleImageError = (e) => {
  e.target.src = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTAwIiBoZWlnaHQ9IjEwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwIiBoZWlnaHQ9IjEwMCIgZmlsbD0iIzMzMyIvPjx0ZXh0IHg9IjUwIiB5PSI1NSIgZm9udC1mYW1pbHk9IkFyaWFsIiBmb250LXNpemU9IjMwIiBmaWxsPSIjNjY2IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBkb21pbmFudC1iYXNlbGluZT0ibWlkZGxlIj7wn5C2PC90ZXh0Pjwvc3ZnPg=='
}

watch(currentSong, (newSong, oldSong) => {
  if (newSong && newSong.url) {
    if (newSong.id !== oldSong?.id) {
      currentTime.value = 0
      duration.value = 0
      
      nextTick(() => {
        if (audioRef.value && isPlaying.value) {
          audioRef.value.load()
          audioRef.value.play().catch(e => console.log('自动播放被阻止:', e))
        }
      })
    }
  }
}, { deep: false })

watch(isPlaying, (playing) => {
  if (!audioRef.value) return
  
  if (playing && currentSong.value) {
    audioRef.value.play().catch(e => console.log('播放失败:', e))
  } else {
    audioRef.value.pause()
  }
})

import { nextTick } from 'vue'

onMounted(() => {
  currentTime.value = playerStore.currentTime
  duration.value = playerStore.duration
})

onUnmounted(() => {
  if (audioRef.value) {
    audioRef.value.pause()
  }
})
</script>

<style scoped>
.music-player {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background: var(--bg-secondary);
  backdrop-filter: blur(20px);
  border-top: 1px solid var(--border-color);
  z-index: 1000;
  padding: 15px 0;
  transition: background 0.3s ease;
}

.player-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.player-left {
  min-width: 200px;
}

.song-info-mini {
  display: flex;
  align-items: center;
  gap: 12px;
  cursor: pointer;
  transition: transform 0.2s ease;
}

.song-info-mini:hover {
  transform: translateX(3px);
}

.song-info-mini:hover .mini-cover {
  box-shadow: 0 4px 12px rgba(233, 69, 96, 0.3);
}

.mini-cover {
  width: 50px;
  height: 50px;
  border-radius: 8px;
  overflow: hidden;
  flex-shrink: 0;
  transition: box-shadow 0.2s ease;
}

.mini-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.mini-details {
  overflow: hidden;
}

.mini-name {
  font-size: 14px;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  font-weight: 500;
}

.mini-artist {
  font-size: 12px;
  color: var(--text-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  margin-top: 2px;
}

.no-song {
  color: var(--text-muted-light);
  font-size: 14px;
}

.player-center {
  flex: 1;
  max-width: 500px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
}

.controls {
  display: flex;
  align-items: center;
  gap: 20px;
}

.control-btn {
  background: transparent;
  border: none;
  color: var(--text-primary);
  font-size: 20px;
  cursor: pointer;
  padding: 8px;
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
  font-size: 28px;
  background: var(--accent-gradient);
  width: 50px;
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 1;
}

.play-btn:hover {
  transform: scale(1.15);
  box-shadow: 0 5px 20px rgba(233, 69, 96, 0.5);
}

.progress-container {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
}

.time {
  font-size: 12px;
  color: var(--text-muted);
  min-width: 40px;
  text-align: center;
}

.progress-bar {
  flex: 1;
  height: 4px;
  background: var(--border-color);
  border-radius: 2px;
  position: relative;
  cursor: pointer;
}

.progress-bar:hover {
  height: 6px;
}

.progress-fill {
  height: 100%;
  background: var(--accent-gradient);
  border-radius: 2px;
  position: relative;
}

.progress-thumb {
  width: 12px;
  height: 12px;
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

.player-right {
  min-width: 200px;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 15px;
}

.mode-info {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
}

.mode-label {
  font-size: 10px;
  color: var(--text-muted-light);
}

.mode-value {
  font-size: 12px;
  color: var(--accent-primary);
  font-weight: 500;
}

.loop-btn {
  background: transparent;
  border: none;
  font-size: 18px;
  cursor: pointer;
  padding: 6px;
  border-radius: 50%;
  transition: all 0.3s ease;
  opacity: 0.7;
}

.loop-btn:hover {
  opacity: 1;
  background: var(--bg-card-hover);
  transform: scale(1.1);
}

.volume-container {
  display: flex;
  align-items: center;
  gap: 8px;
}

.volume-btn {
  background: transparent;
  border: none;
  font-size: 16px;
  cursor: pointer;
  padding: 4px;
  opacity: 0.7;
  transition: opacity 0.3s ease;
}

.volume-btn:hover {
  opacity: 1;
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

audio {
  display: none;
}

@media (max-width: 768px) {
  .player-container {
    flex-direction: column;
    gap: 15px;
  }
  
  .player-left,
  .player-right {
    min-width: 100%;
    justify-content: center;
  }
  
  .player-center {
    max-width: 100%;
  }
  
  .mode-info {
    display: none;
  }
}
</style>
