<template>
  <div class="settings-page">
    <div class="settings-container">
      <h2>设置</h2>
      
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

const authStore = useAuthStore()
const user = computed(() => authStore.user)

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
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(20px);
  border-radius: 20px;
  padding: 40px;
}

h2 {
  font-size: 28px;
  margin-bottom: 30px;
  color: #fff;
}

.setting-section {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 15px;
  padding: 25px;
  margin-bottom: 20px;
}

.setting-section h3 {
  font-size: 20px;
  margin-bottom: 15px;
  color: #fff;
}

.description {
  color: rgba(255, 255, 255, 0.6);
  margin-bottom: 20px;
  font-size: 14px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 10px;
  color: rgba(255, 255, 255, 0.8);
}

.form-group input {
  width: 100%;
  padding: 14px 18px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.05);
  color: #fff;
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
  border-color: #e94560;
  background: rgba(255, 255, 255, 0.1);
}

.test-btn {
  padding: 12px 20px;
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.05);
  color: rgba(255, 255, 255, 0.8);
  font-size: 14px;
  cursor: pointer;
  transition: all 0.3s ease;
  white-space: nowrap;
}

.test-btn:hover:not(:disabled) {
  border-color: #e94560;
  background: rgba(233, 69, 96, 0.1);
  color: #fff;
}

.test-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.form-group .hint {
  color: rgba(255, 255, 255, 0.4);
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
  color: rgba(255, 255, 255, 0.8);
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
  background: linear-gradient(45deg, #e94560, #ff6b6b);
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
  color: rgba(255, 255, 255, 0.7);
  margin-bottom: 10px;
  font-size: 14px;
}

.user-info p span {
  color: rgba(255, 255, 255, 0.4);
}
</style>
