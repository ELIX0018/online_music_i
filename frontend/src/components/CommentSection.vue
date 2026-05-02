<template>
  <div class="comment-section">
    <div class="comment-header">
      <h3>💬 评论区 ({{ totalComments }})</h3>
    </div>
    
    <div class="comment-input-section">
      <textarea 
        v-model="newComment"
        placeholder="写下你的评论..."
        class="comment-input"
        maxlength="500"
        @keydown.ctrl.enter="submitComment"
      />
      <div class="comment-input-footer">
        <span class="char-count">{{ newComment.length }}/500</span>
        <button 
          @click="submitComment" 
          class="submit-btn"
          :disabled="!newComment.trim() || submitting"
        >
          {{ submitting ? '发表中...' : '发表评论' }}
        </button>
      </div>
    </div>
    
    <div v-if="loading" class="comments-loading">
      <p>加载评论中...</p>
    </div>
    
    <div v-else-if="comments.length === 0" class="no-comments">
      <p>暂无评论，快来发表第一条评论吧！</p>
    </div>
    
    <div v-else class="comments-list">
      <div 
        v-for="comment in comments" 
        :key="comment.id" 
        class="comment-item"
      >
        <div class="comment-avatar">
          {{ comment.username.charAt(0).toUpperCase() }}
        </div>
        
        <div class="comment-content">
          <div class="comment-header-row">
            <span class="comment-username">{{ comment.username }}</span>
            <span class="comment-time">{{ formatTime(comment.created_at) }}</span>
          </div>
          
          <div class="comment-text">{{ comment.content }}</div>
          
          <div class="comment-actions">
            <button 
              @click="toggleLike(comment)" 
              class="action-btn like-btn"
              :class="{ 'liked': comment.is_liked }"
            >
              <span class="like-icon">{{ comment.is_liked ? '❤️' : '🤍' }}</span>
              <span class="like-count">{{ comment.like_count > 0 ? comment.like_count : '' }}</span>
            </button>
            
            <button 
              @click="toggleReply(comment)" 
              class="action-btn reply-btn"
            >
              回复
            </button>
          </div>
          
          <div v-if="replyingTo === comment.id" class="reply-input-section">
            <textarea 
              v-model="replyContent"
              placeholder="回复 @{{ comment.username }}..."
              class="reply-input"
              maxlength="500"
            />
            <div class="reply-actions">
              <button @click="replyingTo = null" class="cancel-reply-btn">
                取消
              </button>
              <button 
                @click="submitReply(comment)" 
                class="submit-reply-btn"
                :disabled="!replyContent.trim() || submitting"
              >
                发送
              </button>
            </div>
          </div>
          
          <div v-if="comment.replies && comment.replies.length > 0" class="replies-list">
            <div 
              v-for="reply in comment.replies" 
              :key="reply.id" 
              class="reply-item"
            >
              <div class="reply-avatar">
                {{ reply.username.charAt(0).toUpperCase() }}
              </div>
              <div class="reply-content">
                <div class="reply-header">
                  <span class="reply-username">{{ reply.username }}</span>
                  <span class="reply-time">{{ formatTime(reply.created_at) }}</span>
                </div>
                <div class="reply-text">{{ reply.content }}</div>
                <div class="reply-actions">
                  <button 
                    @click="toggleLike(reply)" 
                    class="action-btn like-btn small"
                    :class="{ 'liked': reply.is_liked }"
                  >
                    <span class="like-icon">{{ reply.is_liked ? '❤️' : '🤍' }}</span>
                    <span class="like-count">{{ reply.like_count > 0 ? reply.like_count : '' }}</span>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <div v-if="hasMore && !loading" class="load-more-section">
      <button 
        @click="loadMoreComments" 
        class="load-more-btn"
        :disabled="loadingMore"
      >
        {{ loadingMore ? '加载中...' : '加载更多评论' }}
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import api from '../api'

const props = defineProps({
  song: {
    type: Object,
    required: true
  }
})

const newComment = ref('')
const replyContent = ref('')
const replyingTo = ref(null)
const comments = ref([])
const loading = ref(false)
const submitting = ref(false)
const loadingMore = ref(false)
const currentPage = ref(1)
const totalComments = ref(0)
const hasMore = ref(false)

const loadComments = async (page = 1, append = false) => {
  if (!props.song?.song) return
  
  loading.value = page === 1 && !append
  loadingMore.value = page > 1
  
  try {
    const encodedSongName = encodeURIComponent(props.song.song)
    const response = await api.get(`/comments/${encodedSongName}?page=${page}&per_page=10`)
    
    if (response.data.code === 200) {
      const data = response.data.data
      totalComments.value = data.total
      
      if (append) {
        comments.value = [...comments.value, ...data.comments]
      } else {
        comments.value = data.comments
      }
      
      currentPage.value = page
      hasMore.value = page < data.pages
    }
  } catch (e) {
    console.error('加载评论失败:', e)
  } finally {
    loading.value = false
    loadingMore.value = false
  }
}

const loadMoreComments = () => {
  loadComments(currentPage.value + 1, true)
}

const submitComment = async () => {
  if (!newComment.value.trim() || !props.song?.song) return
  
  submitting.value = true
  
  try {
    const response = await api.post('/comments', {
      song_name: props.song.song,
      song_id: props.song.id,
      song_pic: props.song.pic,
      song_url: props.song.url,
      song_sing: props.song.sing,
      content: newComment.value.trim()
    })
    
    if (response.data.code === 200) {
      newComment.value = ''
      loadComments(1, false)
    }
  } catch (e) {
    console.error('发表评论失败:', e)
    alert('发表评论失败，请稍后重试')
  } finally {
    submitting.value = false
  }
}

const submitReply = async (comment) => {
  if (!replyContent.value.trim()) return
  
  submitting.value = true
  
  try {
    const response = await api.post('/comments', {
      song_name: props.song.song,
      song_id: props.song.id,
      song_pic: props.song.pic,
      song_url: props.song.url,
      song_sing: props.song.sing,
      content: replyContent.value.trim(),
      parent_id: comment.id
    })
    
    if (response.data.code === 200) {
      replyContent.value = ''
      replyingTo.value = null
      loadComments(1, false)
    }
  } catch (e) {
    console.error('回复评论失败:', e)
    alert('回复失败，请稍后重试')
  } finally {
    submitting.value = false
  }
}

const toggleLike = async (comment) => {
  try {
    const response = await api.post(`/comments/${comment.id}/like`)
    
    if (response.data.code === 200) {
      comment.like_count = response.data.data.like_count
      comment.is_liked = response.data.data.is_liked
    }
  } catch (e) {
    console.error('点赞失败:', e)
  }
}

const toggleReply = (comment) => {
  if (replyingTo.value === comment.id) {
    replyingTo.value = null
    replyContent.value = ''
  } else {
    replyingTo.value = comment.id
    replyContent.value = ''
  }
}

const formatTime = (timeStr) => {
  if (!timeStr) return ''
  
  const date = new Date(timeStr)
  const now = new Date()
  const diff = now - date
  
  if (diff < 60000) {
    return '刚刚'
  }
  
  if (diff < 3600000) {
    return `${Math.floor(diff / 60000)}分钟前`
  }
  
  if (diff < 86400000) {
    return `${Math.floor(diff / 3600000)}小时前`
  }
  
  if (diff < 604800000) {
    return `${Math.floor(diff / 86400000)}天前`
  }
  
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  
  if (year === now.getFullYear()) {
    return `${month}-${day}`
  }
  
  return `${year}-${month}-${day}`
}

watch(() => props.song, (newSong) => {
  if (newSong?.song) {
    currentPage.value = 1
    comments.value = []
    loadComments(1, false)
  }
}, { deep: true })

onMounted(() => {
  if (props.song?.song) {
    loadComments(1, false)
  }
})
</script>

<style scoped>
.comment-section {
  width: 100%;
  max-width: 500px;
  margin-top: 20px;
  padding: 20px;
  background: var(--bg-card);
  border-radius: 15px;
  border: 1px solid var(--border-color);
  box-sizing: border-box;
}

.comment-header h3 {
  font-size: 18px;
  color: var(--text-primary);
  margin-bottom: 15px;
}

.comment-input-section {
  margin-bottom: 20px;
}

.comment-input {
  width: 100%;
  min-height: 80px;
  padding: 12px 15px;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  background: var(--input-bg);
  color: var(--text-primary);
  font-size: 14px;
  resize: vertical;
  box-sizing: border-box;
}

.comment-input:focus {
  outline: none;
  border-color: var(--accent-primary);
}

.comment-input-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 10px;
}

.char-count {
  font-size: 12px;
  color: var(--text-muted);
}

.submit-btn {
  padding: 8px 20px;
  border: none;
  border-radius: 20px;
  background: var(--accent-gradient);
  color: #fff;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.submit-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(233, 69, 96, 0.4);
}

.submit-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.comments-loading,
.no-comments {
  text-align: center;
  padding: 40px 20px;
  color: var(--text-muted);
  font-size: 14px;
}

.comments-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.comment-item {
  display: flex;
  gap: 12px;
  padding-bottom: 20px;
  border-bottom: 1px solid var(--border-color);
}

.comment-item:last-child {
  border-bottom: none;
  padding-bottom: 0;
}

.comment-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: var(--accent-gradient);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-weight: 600;
  font-size: 16px;
  flex-shrink: 0;
}

.comment-content {
  flex: 1;
  min-width: 0;
}

.comment-header-row {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 6px;
}

.comment-username {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
}

.comment-time {
  font-size: 12px;
  color: var(--text-muted);
}

.comment-text {
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.6;
  margin-bottom: 8px;
  word-break: break-word;
}

.comment-actions {
  display: flex;
  gap: 15px;
}

.action-btn {
  background: transparent;
  border: none;
  padding: 4px 8px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s ease;
  font-size: 13px;
  color: var(--text-muted);
  display: flex;
  align-items: center;
  gap: 4px;
}

.action-btn:hover {
  background: var(--bg-card-hover);
}

.like-btn.liked {
  color: var(--accent-primary);
}

.like-icon {
  font-size: 14px;
}

.like-count {
  min-width: 14px;
  font-size: 12px;
}

.reply-input-section {
  margin-top: 12px;
  padding: 12px;
  background: var(--bg-card-hover);
  border-radius: 10px;
}

.reply-input {
  width: 100%;
  min-height: 60px;
  padding: 10px 12px;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--input-bg);
  color: var(--text-primary);
  font-size: 13px;
  resize: vertical;
  box-sizing: border-box;
}

.reply-input:focus {
  outline: none;
  border-color: var(--accent-primary);
}

.reply-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 10px;
}

.cancel-reply-btn {
  padding: 6px 16px;
  border: 1px solid var(--border-color);
  border-radius: 15px;
  background: transparent;
  color: var(--text-secondary);
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.cancel-reply-btn:hover {
  background: var(--bg-card-hover);
}

.submit-reply-btn {
  padding: 6px 16px;
  border: none;
  border-radius: 15px;
  background: var(--accent-gradient);
  color: #fff;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}

.submit-reply-btn:hover:not(:disabled) {
  box-shadow: 0 2px 8px rgba(233, 69, 96, 0.4);
}

.submit-reply-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.replies-list {
  margin-top: 12px;
  padding-left: 15px;
  border-left: 2px solid var(--border-color);
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.reply-item {
  display: flex;
  gap: 10px;
}

.reply-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: linear-gradient(135deg, #60a5fa, #3b82f6);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-weight: 600;
  font-size: 12px;
  flex-shrink: 0;
}

.reply-content {
  flex: 1;
  min-width: 0;
}

.reply-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}

.reply-username {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
}

.reply-time {
  font-size: 11px;
  color: var(--text-muted);
}

.reply-text {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.5;
  word-break: break-word;
}

.reply-actions {
  margin-top: 4px;
}

.action-btn.small {
  padding: 2px 6px;
  font-size: 12px;
}

.load-more-section {
  text-align: center;
  margin-top: 20px;
}

.load-more-btn {
  padding: 10px 24px;
  border: 1px solid var(--border-color);
  border-radius: 20px;
  background: transparent;
  color: var(--text-secondary);
  font-size: 14px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.load-more-btn:hover:not(:disabled) {
  background: var(--bg-card-hover);
  border-color: var(--accent-primary);
  color: var(--accent-primary);
}

.load-more-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

@media (max-width: 600px) {
  .comment-section {
    padding: 15px;
    margin-top: 15px;
  }
  
  .comment-item {
    gap: 10px;
  }
  
  .comment-avatar {
    width: 36px;
    height: 36px;
    font-size: 14px;
  }
  
  .replies-list {
    padding-left: 10px;
  }
  
  .reply-avatar {
    width: 28px;
    height: 28px;
    font-size: 11px;
  }
}
</style>
