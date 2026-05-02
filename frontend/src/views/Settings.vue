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
        <p class="description">配置音乐 API 地址，用于获取歌曲列表</p>
        
        <div class="form-group">
          <label>当前 API 地址</label>
          <div class="input-with-btn">
            <input 
              v-model="apiUrl" 
              type="text" 
              placeholder="请输入 API 地址"
            />
            <button 
              @click="testApiConnection" 
              class="test-btn"
              :disabled="testing || !apiUrl.trim()"
            >
              {{ testing ? '测试中...' : '测试连接' }}
            </button>
          </div>
          <p class="hint">格式示例：http://example.com/api/songs</p>
        </div>
        
        <div class="api-format">
          <h4>API 返回格式要求：</h4>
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
          <p><span>当前 API 地址：</span>{{ user?.api_url || '未设置' }}</p>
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
const saving = ref(false)
const testing = ref(false)
const message = ref('')
const isSuccess = ref(false)

const testApiConnection = async () => {
  testing.value = true
  message.value = ''
  
  try {
    const result = await authStore.testApiUrl(apiUrl.value)
    message.value = result.message
    isSuccess.value = result.success
  } catch (e) {
    message.value = '网络错误，请稍后重试'
    isSuccess.value = false
  } finally {
    testing.value = false
  }
}

const saveApiUrl = async () => {
  saving.value = true
  message.value = ''
  
  try {
    const result = await authStore.updateApiUrl(apiUrl.value)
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
