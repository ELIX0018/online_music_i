<template>
  <div 
    v-if="isVisible && currentSong && !isOnPlayerPage" 
    class="lyric-float"
    :class="{ 'is-dragging': isDragging }"
    :style="{ left: position.x + 'px', top: position.y + 'px' }"
    @mousedown="startDrag"
  >
    <div class="float-header">
      <div class="float-title">
        <span class="song-name">{{ currentSong.song }}</span>
        <span class="song-artist">- {{ currentSong.sing }}</span>
      </div>
      <div class="float-controls">
        <button @click.stop="minimizeFloat" class="control-btn" :title="isMinimized ? '展开' : '最小化'">
          {{ isMinimized ? '□' : '−' }}
        </button>
        <button @click.stop="closeFloat" class="control-btn close" title="关闭">✕</button>
      </div>
    </div>
    
    <div v-if="!isMinimized" class="float-content">
      <div v-if="lyricsLoading" class="lyrics-loading">
        <span>歌词加载中...</span>
      </div>
      <div v-else-if="lyrics.length === 0" class="no-lyrics">
        <span>暂无歌词</span>
      </div>
      <div v-else class="lyrics-display">
        <div class="lyric-line prev-line">
          {{ prevLyricText || '...' }}
        </div>
        <div class="lyric-line current-line">
          {{ currentLyricText || '...' }}
        </div>
        <div class="lyric-line next-line">
          {{ nextLyricText || '...' }}
        </div>
      </div>
    </div>
    
    <div v-if="isMinimized" class="float-minimized">
      <span>{{ currentLyricText || '🎵 播放中...' }}</span>
    </div>
  </div>
  
  <button 
    v-if="!isVisible && currentSong && !isOnPlayerPage"
    class="lyric-float-toggle"
    :style="{ left: (position.x + 20) + 'px', top: position.y + 'px' }"
    @click="showFloat"
    title="显示歌词"
  >
    📜
  </button>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { usePlayerStore } from '../stores/player'
import { useRoute } from 'vue-router'

const route = useRoute()
const playerStore = usePlayerStore()

const currentSong = computed(() => playerStore.currentSong)
const lyrics = computed(() => playerStore.lyrics)
const currentLyricIndex = computed(() => playerStore.currentLyricIndex)
const currentLyric = computed(() => playerStore.currentLyric)
const nextLyric = computed(() => playerStore.nextLyric)
const lyricsLoading = computed(() => playerStore.lyricsLoading)

const isOnPlayerPage = computed(() => route.path === '/player')

const isVisible = ref(true)
const isMinimized = ref(false)
const isDragging = ref(false)

const position = ref({
  x: 20,
  y: 100
})

const dragOffset = ref({ x: 0, y: 0 })

const currentLyricText = computed(() => {
  if (currentLyric.value) {
    return currentLyric.value.text
  }
  return ''
})

const nextLyricText = computed(() => {
  if (nextLyric.value) {
    return nextLyric.value.text
  }
  const nextIndex = currentLyricIndex.value + 1
  if (nextIndex >= 0 && nextIndex < lyrics.value.length) {
    return lyrics.value[nextIndex].text
  }
  return ''
})

const prevLyricText = computed(() => {
  const prevIndex = currentLyricIndex.value - 1
  if (prevIndex >= 0 && prevIndex < lyrics.value.length) {
    return lyrics.value[prevIndex].text
  }
  return ''
})

const startDrag = (e) => {
  if (e.target.closest('.control-btn')) return
  
  isDragging.value = true
  const rect = e.currentTarget.getBoundingClientRect()
  dragOffset.value = {
    x: e.clientX - rect.left,
    y: e.clientY - rect.top
  }
  
  document.addEventListener('mousemove', onDrag)
  document.addEventListener('mouseup', stopDrag)
}

const onDrag = (e) => {
  if (!isDragging.value) return
  
  const newX = e.clientX - dragOffset.value.x
  const newY = e.clientY - dragOffset.value.y
  
  const maxX = window.innerWidth - 320
  const maxY = window.innerHeight - 200
  
  position.value = {
    x: Math.max(0, Math.min(newX, maxX)),
    y: Math.max(0, Math.min(newY, maxY))
  }
}

const stopDrag = () => {
  isDragging.value = false
  document.removeEventListener('mousemove', onDrag)
  document.removeEventListener('mouseup', stopDrag)
}

const closeFloat = () => {
  isVisible.value = false
}

const showFloat = () => {
  isVisible.value = true
}

const minimizeFloat = () => {
  isMinimized.value = !isMinimized.value
}

const savePosition = () => {
  try {
    localStorage.setItem('lyricFloatPosition', JSON.stringify(position.value))
    localStorage.setItem('lyricFloatVisible', JSON.stringify(isVisible.value))
    localStorage.setItem('lyricFloatMinimized', JSON.stringify(isMinimized.value))
  } catch (e) {
    console.log('保存歌词悬浮框状态失败')
  }
}

const loadPosition = () => {
  try {
    const savedPosition = localStorage.getItem('lyricFloatPosition')
    const savedVisible = localStorage.getItem('lyricFloatVisible')
    const savedMinimized = localStorage.getItem('lyricFloatMinimized')
    
    if (savedPosition) {
      position.value = JSON.parse(savedPosition)
    }
    if (savedVisible !== null) {
      isVisible.value = JSON.parse(savedVisible)
    }
    if (savedMinimized !== null) {
      isMinimized.value = JSON.parse(savedMinimized)
    }
  } catch (e) {
    console.log('加载歌词悬浮框状态失败')
  }
}

watch(position, savePosition, { deep: true })
watch(isVisible, savePosition)
watch(isMinimized, savePosition)

onMounted(() => {
  loadPosition()
})

onUnmounted(() => {
  document.removeEventListener('mousemove', onDrag)
  document.removeEventListener('mouseup', stopDrag)
})
</script>

<style scoped>
.lyric-float {
  position: fixed;
  z-index: 999;
  width: 300px;
  background: var(--bg-card);
  backdrop-filter: blur(20px);
  border-radius: 12px;
  border: 1px solid var(--border-color);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
  overflow: hidden;
  cursor: move;
  transition: box-shadow 0.2s ease, transform 0.1s ease;
}

.lyric-float.is-dragging {
  box-shadow: 0 12px 48px rgba(0, 0, 0, 0.4);
  transform: scale(1.02);
  cursor: grabbing;
}

.float-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 12px;
  background: var(--bg-card-hover);
  border-bottom: 1px solid var(--border-color);
}

.float-title {
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
  font-size: 13px;
}

.song-name {
  color: var(--text-primary);
  font-weight: 500;
}

.song-artist {
  color: var(--text-muted);
}

.float-controls {
  display: flex;
  gap: 4px;
  flex-shrink: 0;
}

.control-btn {
  background: transparent;
  border: none;
  color: var(--text-muted);
  font-size: 14px;
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s ease;
  line-height: 1;
}

.control-btn:hover {
  background: var(--accent-light);
  color: var(--text-primary);
}

.control-btn.close:hover {
  background: var(--accent-primary);
  color: white;
}

.float-content {
  padding: 15px;
  min-height: 80px;
}

.lyrics-loading,
.no-lyrics {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 60px;
  color: var(--text-muted);
  font-size: 13px;
}

.lyrics-display {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.lyric-line {
  text-align: center;
  padding: 4px 8px;
  border-radius: 6px;
  transition: all 0.3s ease;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.prev-line,
.next-line {
  font-size: 13px;
  color: var(--text-muted);
  opacity: 0.6;
}

.current-line {
  font-size: 15px;
  font-weight: 600;
  color: var(--accent-primary);
  background: var(--accent-light);
}

.float-minimized {
  padding: 10px 12px;
  font-size: 13px;
  color: var(--text-secondary);
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.lyric-float-toggle {
  position: fixed;
  z-index: 999;
  width: 40px;
  height: 40px;
  background: var(--accent-gradient);
  border: none;
  border-radius: 50%;
  font-size: 18px;
  cursor: pointer;
  box-shadow: 0 4px 16px rgba(233, 69, 96, 0.4);
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
}

.lyric-float-toggle:hover {
  transform: scale(1.1);
  box-shadow: 0 6px 24px rgba(233, 69, 96, 0.5);
}

@media (max-width: 768px) {
  .lyric-float {
    width: calc(100% - 40px);
    left: 20px !important;
    right: 20px;
  }
}
</style>
