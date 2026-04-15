<template>
  <div class="rag">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>RAG 问答</span>
          <el-button type="primary" plain @click="goBack">
            <el-icon><ArrowLeft /></el-icon>
            返回
          </el-button>
        </div>
      </template>
      
      <div class="rag-container">
        <div class="rag-sidebar">
          <h3>数据库选择</h3>
          <div class="database-selector">
            <el-select 
              v-model="selectedDatabase" 
              placeholder="请选择RAG数据库"
              style="width: 100%; margin-bottom: 15px;"
              @change="clearMessages"
            >
              <el-option 
                v-for="db in databases" 
                :key="db.id" 
                :label="db.name"
                :value="db.id"
              >
                <div class="option-content">
                  <div class="option-name">{{ db.name }}</div>
                  <div class="option-meta">{{ db.created_at }}</div>
                </div>
              </el-option>
            </el-select>
            <el-button type="primary" @click="loadDatabases" :loading="loading">
              <el-icon><Refresh /></el-icon>
              刷新列表
            </el-button>
          </div>
          
          <div v-if="databases.length === 0" class="empty-databases">
            <el-empty description="暂无RAG数据库，请先处理PDF文件" />
          </div>
        </div>
        
        <div class="rag-main">
          <div class="chat-container">
            <div class="chat-messages" ref="messagesContainer">
              <div 
                v-for="(message, index) in messages" 
                :key="index" 
                :class="['message', message.role]">
                <div class="message-content">
                  <div class="message-header">
                    <span class="message-role">{{ message.role === 'user' ? '用户' : 'AI' }}</span>
                    <span class="message-time">{{ message.time }}</span>
                  </div>
                  <div class="message-text">{{ message.content }}</div>
                  <div v-if="message.sources && message.sources.length > 0" class="message-sources">
                    <h4>参考来源:</h4>
                    <div v-for="(source, idx) in message.sources" :key="idx" class="source-item">
                      <el-button type="primary" link @click="openSource(source)">
                        {{ source.title || source.filename }}
                      </el-button>
                      <div class="source-preview">{{ source.content.substring(0, 100) }}...</div>
                    </div>
                  </div>
                </div>
              </div>
              
              <div v-if="messages.length === 0" class="empty-messages">
                <el-empty description="开始提问吧" />
              </div>
            </div>
            
            <div class="chat-input">
              <el-input
            v-model="userInput"
            type="textarea"
            :rows="3"
            placeholder="输入您的问题..."
            @keydown.enter.prevent="sendMessage"
            :disabled="sending"
          />
              <div class="input-actions">
                <el-button 
                  type="primary" 
                  @click="sendMessage" 
                  :loading="sending"
                  :disabled="!selectedDatabase || !userInput.trim()">
                  发送
                </el-button>
                <el-button @click="clearMessages">
                  清空对话
                </el-button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Refresh } from '@element-plus/icons-vue'

const router = useRouter()

// 状态
const databases = ref<any[]>([])
const selectedDatabase = ref<string>('')
const messages = ref<any[]>([])
const userInput = ref('')
const loading = ref(false)
const sending = ref(false)
const messagesContainer = ref<HTMLElement>()

// 方法
const goBack = () => {
  router.back()
}

const loadDatabases = async () => {
  loading.value = true
  try {
    const response = await fetch('/api/rag/databases')
    if (response.ok) {
      const data = await response.json()
      databases.value = data.databases || []
      // 如果有数据库，默认选择第一个
      if (databases.value.length > 0 && !selectedDatabase.value) {
        selectedDatabase.value = databases.value[0].id
      }
    } else {
      throw new Error('加载数据库失败')
    }
  } catch (error) {
    ElMessage.error('加载数据库失败: ' + error)
  } finally {
    loading.value = false
  }
}



const sendMessage = async () => {
  if (!selectedDatabase.value) {
    ElMessage.warning('请先选择数据库')
    return
  }
  
  if (!userInput.value.trim()) {
    ElMessage.warning('请输入问题')
    return
  }
  
  const question = userInput.value.trim()
  userInput.value = ''
  
  // 添加用户消息
  messages.value.push({
    role: 'user',
    content: question,
    time: new Date().toLocaleTimeString()
  })
  
  sending.value = true
  try {
    const response = await fetch('/api/rag/query', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        db_path: selectedDatabase.value,
        query: question
      })
    })
    
    if (response.ok) {
      const data = await response.json()
      messages.value.push({
        role: 'assistant',
        content: data.answer,
        time: new Date().toLocaleTimeString()
      })
    } else {
      const errorData = await response.json()
      throw new Error(errorData.detail || '查询失败')
    }
  } catch (error) {
    ElMessage.error('查询失败: ' + error)
    messages.value.push({
      role: 'assistant',
      content: '抱歉，查询失败，请稍后重试。',
      time: new Date().toLocaleTimeString()
    })
  } finally {
    sending.value = false
    scrollToBottom()
  }
}

const clearMessages = () => {
  messages.value = []
}

const scrollToBottom = () => {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}

const openSource = (source: any) => {
  if (source.file_path) {
    window.open(`http://localhost:8001${source.file_path}`, '_blank')
  }
}

// 生命周期
onMounted(() => {
  loadDatabases()
})
</script>

<style scoped>
.rag {
  max-width: 1400px;
  margin: 0 auto;
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.rag-container {
  display: flex;
  gap: 20px;
  height: 600px;
}

.rag-sidebar {
  width: 300px;
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.rag-sidebar h3 {
  margin: 0;
  color: #2c3e50;
}

.database-selector {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.option-content {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.option-name {
  font-weight: bold;
  color: #2c3e50;
}

.option-meta {
  font-size: 12px;
  color: #666;
}

.empty-databases {
  text-align: center;
  padding: 20px;
  margin-top: 20px;
}

.rag-main {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.chat-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  height: 100%;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 4px;
  margin-bottom: 15px;
}

.message {
  margin-bottom: 20px;
  display: flex;
  justify-content: flex-start;
}

.message.user {
  justify-content: flex-end;
}

.message-content {
  max-width: 70%;
  background: white;
  padding: 15px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.message.user .message-content {
  background: #409eff;
  color: white;
}

.message-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 10px;
  font-size: 12px;
  opacity: 0.8;
}

.message-text {
  line-height: 1.6;
}

.message-sources {
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid rgba(0,0,0,0.1);
}

.message-sources h4 {
  margin: 0 0 10px 0;
  font-size: 14px;
}

.source-item {
  margin-bottom: 10px;
  padding: 10px;
  background: rgba(0,0,0,0.05);
  border-radius: 4px;
}

.source-preview {
  font-size: 12px;
  color: #666;
  margin-top: 5px;
}

.empty-messages {
  text-align: center;
  padding: 40px;
}

.chat-input {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.input-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

@media (max-width: 768px) {
  .rag-container {
    flex-direction: column;
    height: auto;
  }
  
  .rag-sidebar {
    width: 100%;
    max-height: 300px;
  }
  
  .rag-main {
    height: 500px;
  }
}
</style>