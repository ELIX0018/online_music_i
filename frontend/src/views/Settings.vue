<template>
  <div class="settings-page">
    <div class="settings-container">
      <h2>设置</h2>
      
      <div class="setting-section">
        <h3>主题设置</h3>
        <p class="description">选择应用主题模式，支持日间、夜间或自动按时间切换</p>
        
        <div class="theme-options">
          <div 
            v-for="option in themeOptions" 
            :key="option.value"
            class="theme-option"
            :class="{ active: themeMode === option.value }"
            @click="setTheme(option.value)"
          >
            <span class="theme-icon">{{ option.icon }}</span>
            <span class="theme-label">{{ option.label }}</span>
          </div>
        </div>
        
        <p class="current-theme-info">
          当前实际主题：<strong>{{ actualThemeLabel }}</strong>
        </p>
      </div>
      
      <div class="setting-section">
        <h3>API 地址配置</h3>
        <p class="description">配置音乐 API 地址，用于获取歌曲列表。系统会自动检测并识别 API 格式类型。两个 API 可以独立配置，互不影响。</p>
        
        <div class="form-group">
          <label>📋 标准格式 API 地址</label>
          <div class="input-with-btn">
            <input 
              v-model="apiUrl" 
              type="text" 
              placeholder="请输入标准格式 API 地址"
            />
            <button 
              @click="testStandardApiConnection" 
              class="test-btn"
              :disabled="testingStandard || !apiUrl.trim()"
            >
              {{ testingStandard ? '测试中...' : '测试连接' }}
            </button>
          </div>
          <p class="hint">格式示例：http://example.com/api/songs</p>
        </div>
        
        <div v-if="detectedStandardApiType" class="api-type-info" :class="detectedStandardApiType.type">
          <div class="api-type-header">
            <span class="api-type-icon">{{ standardApiTypeIcon }}</span>
            <span class="api-type-label">{{ standardApiTypeLabel }}</span>
          </div>
          <p class="api-type-description">{{ detectedStandardApiType.description || detectedStandardApiType.error || '' }}</p>
        </div>
        
        <div class="api-divider"></div>
        
        <div class="form-group">
          <label>🎧 酷狗格式 API 地址</label>
          <div class="input-with-btn">
            <input 
              v-model="kugouApiUrl" 
              type="text" 
              placeholder="请输入酷狗格式 API 地址"
            />
            <button 
              @click="testKugouApiConnection" 
              class="test-btn kugou-test-btn"
              :disabled="testingKugou || !kugouApiUrl.trim()"
            >
              {{ testingKugou ? '测试中...' : '测试连接' }}
            </button>
          </div>
          <p class="hint">格式示例：http://example.com/kugou/songs</p>
        </div>
        
        <div v-if="detectedKugouApiType" class="api-type-info kugou" :class="detectedKugouApiType.type">
          <div class="api-type-header">
            <span class="api-type-icon">{{ kugouApiTypeIcon }}</span>
            <span class="api-type-label">{{ kugouApiTypeLabel }}</span>
          </div>
          <p class="api-type-description">{{ detectedKugouApiType.description || detectedKugouApiType.error || '' }}</p>
        </div>
        
        <div class="api-format">
          <h4>支持的 API 格式：</h4>
          
          <div class="format-section">
            <h5>📋 标准格式：</h5>
            <pre>{
  "code": 200,
  "msg": "成功",
  "data": [
    {
      "song": "歌曲名称",
      "alias": "专辑",
      "sing": "歌手",
      "pic": "封面图URL",
      "id": 歌曲ID,
      "url": "歌曲链接"
    }
  ]
}</pre>
          </div>
          
          <div class="format-section">
            <h5>🎧 酷狗格式：</h5>
            <pre>{
  "JS_CSS_DATE": 20130320,
  "data": [
    {
      "filename": "音乐名称",
      "hash": "音乐id",
      "imgurl": "封面图片",
      "title": "音乐标题",
      "extra": {
        "intro": "音乐简介"
      }
    }
  ]
}</pre>
            <p class="format-note">
              注意：酷狗格式需要通过 hash 获取播放链接，系统会自动调用 
              <code>http://m.kugou.com/app/i/getSongInfo.php?cmd=playInfo&hash=音乐id</code>
            </p>
          </div>
        </div>
        
        <button 
          @click="saveApiUrl" 
          class="save-btn"
          :disabled="saving"
        >
          {{ saving ? '保存中...' : '保存设置' }}
        </button>
        
        <p v-if="message" :class="{ 'success': isSuccess, 'error': !isSuccess }" class="message">
          {{ message }}
        </p>
      </div>
      
      <div class="setting-section">
        <h3>账户信息</h3>
        <div class="user-info">
          <p><span>用户名：</span>{{ user?.username }}</p>
          <p><span>标准格式 API：</span>{{ user?.api_url || '未设置' }}</p>
          <p><span>酷狗格式 API：</span>{{ user?.kugou_api_url || '未设置' }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useAuthStore } from '../stores/auth'
import { useThemeStore } from '../stores/theme'

const authStore = useAuthStore()
const themeStore = useThemeStore()
const user = computed(() => authStore.user)

const themeMode = computed(() => themeStore.themeMode)

const themeOptions = [
  { value: 'light', label: '日间模式', icon: '☀️' },
  { value: 'dark', label: '夜间模式', icon: '🌙' },
  { value: 'auto', label: '自动切换', icon: '🔄' }
]

const actualThemeLabel = computed(() => {
  if (themeStore.themeMode === 'auto') {
    return themeStore.isDark ? '夜间模式' : '日间模式'
  }
  return themeStore.isDark ? '夜间模式' : '日间模式'
})

const setTheme = (mode) => {
  themeStore.setThemeMode(mode)
}

const apiUrl = ref(user.value?.api_url || '')
const kugouApiUrl = ref(user.value?.kugou_api_url || '')
const saving = ref(false)
const testingStandard = ref(false)
const testingKugou = ref(false)
const message = ref('')
const isSuccess = ref(false)
const detectedStandardApiType = ref(null)
const detectedKugouApiType = ref(null)

const getApiTypeLabel = (type) => {
  const labels = {
    'standard': '标准格式API',
    'kugou': '酷狗格式API',
    'unknown': '未知格式',
    'none': '未配置'
  }
  return labels[type] || '未知格式'
}

const getApiTypeIcon = (type) => {
  const icons = {
    'standard': '📋',
    'kugou': '🎧',
    'unknown': '❓',
    'none': '🔒'
  }
  return icons[type] || '❓'
}

const standardApiTypeLabel = computed(() => {
  if (!detectedStandardApiType.value) return ''
  return getApiTypeLabel(detectedStandardApiType.value.type)
})

const standardApiTypeIcon = computed(() => {
  if (!detectedStandardApiType.value) return ''
  return getApiTypeIcon(detectedStandardApiType.value.type)
})

const kugouApiTypeLabel = computed(() => {
  if (!detectedKugouApiType.value) return ''
  return getApiTypeLabel(detectedKugouApiType.value.type)
})

const kugouApiTypeIcon = computed(() => {
  if (!detectedKugouApiType.value) return ''
  return getApiTypeIcon(detectedKugouApiType.value.type)
})

const testStandardApiConnection = async () => {
  testingStandard.value = true
  message.value = ''
  detectedStandardApiType.value = null
  
  try {
    const result = await authStore.testApiUrl(apiUrl.value)
    message.value = result.message
    isSuccess.value = result.success
    
    if (result.api_type) {
      detectedStandardApiType.value = {
        type: result.api_type,
        description: result.description
      }
    }
  } catch (e) {
    message.value = '网络错误，请稍后重试'
    isSuccess.value = false
  } finally {
    testingStandard.value = false
  }
}

const testKugouApiConnection = async () => {
  testingKugou.value = true
  message.value = ''
  detectedKugouApiType.value = null
  
  try {
    const result = await authStore.testApiUrl(kugouApiUrl.value)
    message.value = result.message
    isSuccess.value = result.success
    
    if (result.api_type) {
      detectedKugouApiType.value = {
        type: result.api_type,
        description: result.description
      }
    }
  } catch (e) {
    message.value = '网络错误，请稍后重试'
    isSuccess.value = false
  } finally {
    testingKugou.value = false
  }
}

const saveApiUrl = async () => {
  saving.value = true
  message.value = ''
  
  try {
    const result = await authStore.updateApiUrl(apiUrl.value, kugouApiUrl.value)
    if (result.success) {
      message.value = '保存成功！'
      isSuccess.value = true
    } else {
      message.value = result.message || '保存失败'
      isSuccess.value = false
    }
  } catch (e) {
    message.value = '网络错误，请稍后重试'
    isSuccess.value = false
  } finally {
    saving.value = false
  }
  
  setTimeout(() => {
    message.value = ''
  }, 3000)
}
</script>

<style scoped>
.settings-page {
  padding: 40px 20px;
  max-width: 800px;
  margin: 0 auto;
}

.settings-container {
  background: var(--bg-card);
  backdrop-filter: blur(20px);
  border-radius: 20px;
  padding: 40px;
}

h2 {
  font-size: 28px;
  margin-bottom: 30px;
  color: var(--text-primary);
}

.setting-section {
  background: var(--bg-card);
  border-radius: 15px;
  padding: 25px;
  margin-bottom: 20px;
  border: 1px solid var(--border-color);
}

.setting-section h3 {
  font-size: 20px;
  margin-bottom: 15px;
  color: var(--text-primary);
}

.description {
  color: var(--text-muted);
  margin-bottom: 20px;
  font-size: 14px;
}

.theme-options {
  display: flex;
  gap: 15px;
  flex-wrap: wrap;
}

.theme-option {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 20px 30px;
  border-radius: 12px;
  background: var(--bg-card);
  border: 2px solid var(--border-color);
  cursor: pointer;
  transition: all 0.3s ease;
  min-width: 100px;
}

.theme-option:hover {
  border-color: var(--accent-primary);
  background: var(--bg-card-hover);
}

.theme-option.active {
  border-color: var(--accent-primary);
  background: var(--accent-light);
  box-shadow: 0 0 0 3px rgba(233, 69, 96, 0.1);
}

.theme-icon {
  font-size: 28px;
}

.theme-label {
  font-size: 14px;
  color: var(--text-secondary);
  font-weight: 500;
}

.theme-option.active .theme-label {
  color: var(--accent-primary);
}

.current-theme-info {
  margin-top: 15px;
  padding: 12px 16px;
  background: var(--bg-card);
  border-radius: 8px;
  font-size: 14px;
  color: var(--text-secondary);
}

.current-theme-info strong {
  color: var(--accent-primary);
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 10px;
  color: var(--text-secondary);
}

.form-group input {
  width: 100%;
  padding: 14px 18px;
  border: 1px solid var(--input-border);
  border-radius: 10px;
  background: var(--input-bg);
  color: var(--text-primary);
  font-size: 14px;
  transition: all 0.3s ease;
}

.form-group .input-with-btn {
  display: flex;
  gap: 10px;
}

.form-group .input-with-btn input {
  flex: 1;
}

.form-group input:focus {
  outline: none;
  border-color: var(--accent-primary);
  background: var(--bg-card-hover);
}

.test-btn {
  padding: 12px 20px;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  background: var(--bg-card);
  color: var(--text-secondary);
  font-size: 14px;
  cursor: pointer;
  transition: all 0.3s ease;
  white-space: nowrap;
}

.test-btn:hover:not(:disabled) {
  border-color: var(--accent-primary);
  background: var(--accent-light);
  color: var(--text-primary);
}

.test-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.form-group .hint {
  color: var(--text-muted-light);
  font-size: 12px;
  margin-top: 8px;
}

.api-type-info {
  padding: 15px;
  border-radius: 10px;
  margin-bottom: 20px;
  border: 1px solid var(--border-color);
}

.api-type-info.standard {
  background: rgba(168, 230, 207, 0.1);
  border-color: #4ade80;
}

.api-type-info.kugou {
  background: rgba(96, 165, 250, 0.1);
  border-color: #60a5fa;
}

.api-type-info.unknown {
  background: rgba(251, 191, 36, 0.1);
  border-color: #fbbf24;
}

.api-type-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}

.api-type-icon {
  font-size: 24px;
}

.api-type-label {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.api-type-description {
  font-size: 13px;
  color: var(--text-muted);
  margin: 0;
}

.api-divider {
  height: 1px;
  background: var(--border-color);
  margin: 25px 0;
  position: relative;
}

.api-divider::before {
  content: '或';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  background: var(--bg-card);
  padding: 0 15px;
  color: var(--text-muted-light);
  font-size: 12px;
}

.api-format {
  background: rgba(0, 0, 0, 0.2);
  border-radius: 10px;
  padding: 20px;
  margin-bottom: 20px;
}

.api-format h4 {
  color: var(--text-secondary);
  margin-bottom: 15px;
  font-size: 14px;
}

.api-format pre {
  color: #a8e6cf;
  font-size: 13px;
  line-height: 1.6;
  overflow-x: auto;
  white-space: pre-wrap;
}

.format-section {
  margin-bottom: 20px;
  padding: 15px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
}

.format-section:last-child {
  margin-bottom: 0;
}

.format-section h5 {
  color: var(--text-primary);
  margin-bottom: 10px;
  font-size: 14px;
}

.format-note {
  margin-top: 10px;
  padding: 10px;
  background: rgba(96, 165, 250, 0.1);
  border-radius: 6px;
  font-size: 12px;
  color: var(--text-muted);
  line-height: 1.6;
}

.format-note code {
  background: rgba(0, 0, 0, 0.2);
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 11px;
  color: #60a5fa;
}

.save-btn {
  padding: 12px 30px;
  border: none;
  border-radius: 10px;
  background: var(--accent-gradient);
  color: #fff;
  font-size: 15px;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.3s ease;
}

.save-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 30px rgba(233, 69, 96, 0.4);
}

.save-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.message {
  margin-top: 15px;
  padding: 12px;
  border-radius: 8px;
  text-align: center;
  font-size: 14px;
}

.message.success {
  background: rgba(168, 230, 207, 0.2);
  color: #a8e6cf;
}

.message.error {
  background: rgba(255, 107, 107, 0.2);
  color: #ff6b6b;
}

.user-info {
  margin-top: 15px;
}

.user-info p {
  color: var(--text-secondary);
  margin-bottom: 10px;
  font-size: 14px;
}

.user-info p span {
  color: var(--text-muted-light);
}
</style>
