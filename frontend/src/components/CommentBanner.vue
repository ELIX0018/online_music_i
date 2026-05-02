<template>
  <div v-if="hasComments" class="comment-banner" @click="playSong">
    <div class="banner-content">
      <div class="banner-icon">💬</div>
      <div class="banner-text">
        <span class="comment-content">"{{ currentComment?.content }}"</span>
        <span class="comment-username">— {{ currentComment?.username || '匿名用户' }}</span>
        <span class="separator">|</span>
        <span class="song-info">
          <span class="song-name">{{ currentComment?.song_name }}</span>
          <span class="song-artist" v-if="currentComment?.song_sing">{{ currentComment.song_sing }}</span>
        </span>
      </div>
      <div class="banner-hint">点击播放</div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { usePlayerStore } from '../stores/player'
import api from '../api'

const router = useRouter()
const playerStore = usePlayerStore()

const comments = ref([])
const currentIndex = ref(0)
const intervalId = ref(null)

const hasComments = computed(() => comments.value.length > 0)

const currentComment = computed(() => {
  if (comments.value.length === 0) return null
  return comments.value[currentIndex.value % comments.value.length]
})

const fetchLatestComments = async () => {
  try {
    const response = await api.get('/comments/latest?limit=20')
    if (response.data.code === 200) {
      comments.value = response.data.data.filter(c => c.content && c.song_name)
      
      if (comments.value.length > 0) {
        shuffleComments()
      }
    }
  } catch (e) {
    console.error('获取最新评论失败:', e)
  }
}

const shuffleComments = () => {
  const array = comments.value
  for (let i = array.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [array[i], array[j]] = [array[j], array[i]]
  }
  comments.value = array
}

const startAutoScroll = () => {
  if (intervalId.value) {
    clearInterval(intervalId.value)
  }
  
  intervalId.value = setInterval(() => {
    if (comments.value.length > 0) {
      currentIndex.value = (currentIndex.value + 1) % comments.value.length
    }
  }, 5000)
}

const playSong = async () => {
  if (!currentComment.value) return
  
  const comment = currentComment.value
  
  let song = {
    id: comment.song_id,
    song: comment.song_name,
    sing: comment.song_sing || '',
    pic: comment.song_pic || '',
    url: comment.song_url || '',
    alias: ''
  }
  
  if (song.type === 'kugou' && song.hash && !song.url) {
    try {
      const response = await api.get(`/song/play/${song.hash}`)
      if (response.data.code === 200) {
        const songInfo = response.data.data
        song = {
          ...song,
          ...songInfo
        }
      }
    } catch (e) {
      console.error('获取播放链接失败:', e)
    }
  }
  
  if (!song.url) {
    console.log('无法获取播放链接')
    return
  }
  
  if (playerStore.currentSong?.id === song.id) {
    playerStore.togglePlay()
  } else {
    playerStore.setPlaylist([song], 'list')
    playerStore.playSong(song, 0)
  }
  
  router.push('/player')
}

onMounted(() => {
  fetchLatestComments()
  startAutoScroll()
})

onUnmounted(() => {
  if (intervalId.value) {
    clearInterval(intervalId.value)
  }
})
</script>

<style scoped>
.comment-banner {
  background: linear-gradient(135deg, var(--accent-primary), var(--accent-secondary));
  padding: 14px 20px;
  cursor: pointer;
  position: relative;
  overflow: hidden;
  transition: all 0.3s ease;
  border-radius: 16px;
  margin-bottom: 20px;
  box-shadow: 0 4px 15px rgba(233, 69, 96, 0.2);
}

.comment-banner:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(233, 69, 96, 0.3);
}

.comment-banner::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,0.15), transparent);
  animation: shimmer 3s infinite;
}

@keyframes shimmer {
  0% {
    left: -100%;
  }
  100% {
    left: 100%;
  }
}

.banner-content {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  gap: 15px;
  position: relative;
  z-index: 1;
}

.banner-icon {
  font-size: 22px;
  flex-shrink: 0;
  animation: bounce 2s infinite;
}

@keyframes bounce {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-3px);
  }
}

.banner-text {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 8px;
  white-space: nowrap;
  overflow: hidden;
}

.comment-content {
  color: #fff;
  font-size: 14px;
  font-weight: 500;
  max-width: 30%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  animation: fadeInUp 0.5s ease;
  font-style: italic;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(5px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.comment-username {
  color: rgba(255,255,255,0.9);
  font-size: 13px;
  font-weight: 600;
  flex-shrink: 0;
}

.separator {
  color: rgba(255,255,255,0.5);
  font-size: 14px;
  flex-shrink: 0;
}

.song-info {
  display: flex;
  align-items: center;
  gap: 8px;
  max-width: 40%;
  overflow: hidden;
}

.song-name {
  color: #fff;
  font-size: 14px;
  font-weight: 600;
  background: rgba(255,255,255,0.15);
  padding: 4px 12px;
  border-radius: 14px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 180px;
}

.song-artist {
  color: rgba(255,255,255,0.8);
  font-size: 13px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.banner-hint {
  color: rgba(255,255,255,0.7);
  font-size: 12px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 4px;
  background: rgba(255,255,255,0.1);
  padding: 4px 12px;
  border-radius: 12px;
}

.banner-hint::after {
  content: '▶';
  font-size: 10px;
}

@media (max-width: 768px) {
  .comment-banner {
    padding: 10px 15px;
    border-radius: 12px;
  }
  
  .banner-content {
    gap: 10px;
  }
  
  .banner-icon {
    font-size: 18px;
  }
  
  .comment-content {
    font-size: 12px;
    max-width: 25%;
  }
  
  .comment-username {
    font-size: 11px;
  }
  
  .song-info {
    max-width: 35%;
  }
  
  .song-name {
    font-size: 12px;
    padding: 3px 10px;
    max-width: 100px;
  }
  
  .song-artist {
    display: none;
  }
  
  .banner-hint {
    display: none;
  }
}
</style>
