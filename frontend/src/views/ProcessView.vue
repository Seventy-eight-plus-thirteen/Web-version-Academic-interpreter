<template>
  <div class="process">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>文件处理</span>
          <div class="header-buttons">
            <el-button type="primary" plain @click="openLogWindow" :disabled="!isProcessing">
              <el-icon><View /></el-icon>
              查看日志
            </el-button>
          </div>
        </div>
      </template>
      
      <el-tabs type="border-card" v-model="activeTab">
        <el-tab-pane label="配置选项" name="config">
          <div class="config-section">
            <el-form label-width="140px">
              <el-form-item label="生成选项">
                <el-checkbox-group v-model="generateOptions">
                  <el-checkbox label="generatePPT">生成 PPT</el-checkbox>
                  <el-checkbox label="generateMindmap">生成思维导图</el-checkbox>
                  <el-checkbox label="generateRAG">构建 RAG 数据库</el-checkbox>
                </el-checkbox-group>
              </el-form-item>
              
              <el-form-item label="并发数">
                <el-slider v-model="fileStore.concurrency" :min="1" :max="5" :step="1" />
                <span class="slider-value">{{ fileStore.concurrency }} 个文件同时处理</span>
              </el-form-item>
              
              <el-divider content-position="left">自定义文件名（可选）</el-divider>
              <div class="custom-filenames-section">
                <div class="section-header">
                  <span>为每个批次的文件自定义名称（按上传顺序循环使用）</span>
                </div>
                <div class="filename-inputs">
                  <div 
                    v-for="(_, index) in customFilenames" 
                    :key="index"
                    class="filename-input-item"
                  >
                    <span class="file-index">批次 {{ index + 1 }}</span>
                    <el-input 
                      v-model="customFilenames[index]" 
                      :placeholder="`请输入第 ${index + 1} 批次文件的自定义名称`"
                      clearable
                    />
                  </div>
                </div>
              </div>
            </el-form>
          </div>
        </el-tab-pane>
        
        <el-tab-pane label="文件上传" name="upload">
          <div class="upload-section">
            <el-upload
              class="upload-demo"
              action="#"
              :auto-upload="false"
              :on-change="handleFileChange"
              :file-list="fileList"
              :limit="10"
              :on-exceed="handleExceed"
              multiple
              accept=".pdf"
              drag
            >
              <el-icon class="el-icon--upload"><upload-filled /></el-icon>
              <div class="el-upload__text">拖拽文件到此处，或 <em>点击上传</em></div>
              <template #tip>
                <div class="el-upload__tip">
                  只能上传 PDF 文件，最多上传 10 个文件
                </div>
              </template>
            </el-upload>
            <div class="button-group">
              <el-button type="primary" @click="startProcessing" :loading="isProcessing">
                开始处理
              </el-button>
              <el-button @click="clearFiles">
                清空文件
              </el-button>
            </div>
          </div>
        </el-tab-pane>
        
        <el-tab-pane label="处理进度" name="progress">
          <div class="progress-section">
            <!-- 总进度条 -->
            <div class="overall-progress">
              <h3>总进度</h3>
              <el-progress 
                :percentage="overallProgress" 
                :format="progressFormat"
                :status="overallProgress === 100 ? 'success' : undefined"
                :stroke-width="20"
                :show-text="true"
                :color="progressColors"
              />
              <div class="progress-info">
                <span>总进度: {{ completedFiles }}/{{ totalFiles }} 个文件</span>
                <span>状态: 
                  <el-tag :type="getStatusType(processingStatus)" effect="dark">
                    {{ processingStatus }}
                  </el-tag>
                </span>
              </div>
            </div>
            
            <!-- 详细进度 -->
            <div class="detailed-progress">
              <h3>详细进度</h3>
              <div class="file-progress-list">
                <el-card v-for="file in fileStore.files" :key="file.id" class="file-progress-card">
                  <div class="file-info">
                    <span class="file-name">{{ file.name }}</span>
                    <el-tag :type="getStatusType(getStatusText(file.status))" effect="plain">
                      {{ getStatusText(file.status) }}
                    </el-tag>
                  </div>
                  
                  <!-- 进度条 -->
                  <el-progress 
                    :percentage="file.progress" 
                    :status="getProgressStatus(file.status)"
                    :stroke-width="12"
                    :show-text="true"
                    :format="progressFormat"
                  />
                  
                  <!-- 步骤指示器 -->
                  <div class="step-indicators" v-if="file.status === 'processing'">
                    <div 
                      v-for="(step, index) in processingSteps" 
                      :key="index"
                      :class="['step-item', { active: index < getCurrentStep(file.progress) }]">
                      <div class="step-number">{{ index + 1 }}</div>
                      <div class="step-name">{{ step }}</div>
                    </div>
                  </div>
                  
                  <!-- 错误信息 -->
                  <div class="file-error" v-if="file.error">
                    <el-alert
                      :title="'处理失败'"
                      :description="file.error"
                      type="error"
                      :closable="false"
                    />
                  </div>
                  
                  <!-- 处理结果 -->
                  <div class="file-result" v-if="file.result && file.status === 'completed'">
                    <h4>生成文件</h4>
                    <div class="result-files">
                      <el-button 
                        v-if="file.result.note_file" 
                        type="primary" 
                        link 
                        @click="openFile(file.result.note_file)"
                        class="result-button">
                        <el-icon><Document /></el-icon>
                        笔记文件
                      </el-button>
                      
                      <el-button 
                        v-if="file.result.ppt_file" 
                        type="primary" 
                        link 
                        @click="openFile(file.result.ppt_file)"
                        class="result-button">
                        <el-icon><Present /></el-icon>
                        PPT 文件
                      </el-button>
                      
                      <el-button 
                        v-if="file.result.mindmap_file" 
                        type="primary" 
                        link 
                        @click="openFile(file.result.mindmap_file)"
                        class="result-button">
                        <el-icon><Share /></el-icon>
                        思维导图
                      </el-button>
                      
                      <el-button 
                        v-if="file.result.rag_db" 
                        type="primary" 
                        link 
                        @click="navigateToRAG(file.result.rag_db)"
                        class="result-button">
                        <el-icon><ChatDotRound /></el-icon>
                        RAG 问答
                      </el-button>
                    </div>
                  </div>
                </el-card>
              </div>
            </div>
          </div>
        </el-tab-pane>
        
        <el-tab-pane label="历史记录" name="history">
          <div class="history-section">
            <div class="history-header">
              <h3>处理历史</h3>
              <el-button type="danger" plain @click="clearHistory" size="small">
                清空历史
              </el-button>
            </div>
            <div class="history-list">
              <el-card v-for="file in historyFiles" :key="file.id" class="history-card">
                <div class="history-file-info">
                  <span class="file-name">{{ file.name }}</span>
                  <el-tag type="success" effect="dark">已完成</el-tag>
                </div>
                <div class="history-file-meta">
                  <span>处理时间: {{ file.processedTime || '未知' }}</span>
                  <span>文件大小: {{ formatFileSize(file.size) }}</span>
                </div>
                <div class="history-file-actions">
                  <el-button 
                    v-if="file.result?.note_file" 
                    type="primary" 
                    link 
                    @click="openFile(file.result.note_file)">
                    <el-icon><Document /></el-icon>
                    笔记
                  </el-button>
                  <el-button 
                    v-if="file.result?.ppt_file" 
                    type="primary" 
                    link 
                    @click="openFile(file.result.ppt_file)">
                    <el-icon><Present /></el-icon>
                    PPT
                  </el-button>
                  <el-button 
                    v-if="file.result?.mindmap_file" 
                    type="primary" 
                    link 
                    @click="openFile(file.result.mindmap_file)">
                    <el-icon><Share /></el-icon>
                    思维导图
                  </el-button>
                  <el-button 
                    v-if="file.result?.rag_db" 
                    type="primary" 
                    link 
                    @click="navigateToRAG(file.result.rag_db)">
                    <el-icon><ChatDotRound /></el-icon>
                    RAG问答
                  </el-button>
                </div>
              </el-card>
              <div v-if="historyFiles.length === 0" class="history-empty">
                <el-empty description="暂无处理历史" />
              </div>
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane label="实时日志" name="logs">
          <div class="logs-section">
            <div class="logs-header">
              <h3>处理日志</h3>
              <el-button type="primary" plain @click="clearLogs" size="small">
                清空日志
              </el-button>
            </div>
            <div class="logs-container" ref="logsContainer">
              <div 
                v-for="(log, index) in logs" 
                :key="index" 
                :class="['log-entry', log.level]">
                <span class="log-timestamp">{{ log.timestamp }}</span>
                <span class="log-message">{{ log.message }}</span>
              </div>
              <div v-if="logs.length === 0" class="logs-empty">
                暂无日志
              </div>
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </el-card>
    
    <!-- 文件预览对话框 -->
    <el-dialog v-model="previewVisible" :title="previewTitle" width="90%" :fullscreen="true">
      <div class="file-preview">
        <iframe :src="previewUrl" frameborder="0" width="100%" height="600px"></iframe>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onBeforeUnmount, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { UploadFilled, View, Document, Present, Share, ChatDotRound } from '@element-plus/icons-vue'
import { useFileStore, useConfigStore } from '../stores'

const fileStore = useFileStore()
const configStore = useConfigStore()
const router = useRouter()

// 状态
const activeTab = ref('upload')
const fileList = ref<any[]>([])
const isProcessing = ref(false)
const generateOptions = ref(['generatePPT', 'generateMindmap', 'generateRAG'])
const processingSteps = ref([
  'PDF解析',
  '笔记生成',
  '思维导图生成',
  'PPT生成',
  'RAG构建'
])
const logs = ref<any[]>([])
const ws = ref<WebSocket | null>(null)

// 自定义文件名 - 初始数量与最大并发数一致
const customFilenames = ref<string[]>([])

// 预览相关
const previewVisible = ref(false)
const previewTitle = ref('')
const previewUrl = ref('')

// 计算属性
const totalFiles = computed(() => fileStore.totalFiles)
const completedFiles = computed(() => fileStore.completedFiles)
const overallProgress = computed(() => fileStore.overallProgress)

const processingStatus = computed(() => {
  if (!fileStore.isProcessing) return '就绪'
  if (fileStore.processingFiles > 0) return '处理中'
  if (fileStore.failedFiles > 0) return '部分失败'
  return '完成'
})

// 历史记录
const historyFiles = computed(() => {
  return fileStore.files.filter(file => file.status === 'completed' && file.result)
})

const formatFileSize = (size: number) => {
  if (size < 1024) return size + ' B'
  if (size < 1024 * 1024) return (size / 1024).toFixed(2) + ' KB'
  return (size / (1024 * 1024)).toFixed(2) + ' MB'
}

const clearHistory = () => {
  // 只保留未完成的文件
  fileStore.files = fileStore.files.filter(file => file.status !== 'completed')
  localStorage.removeItem('processedFiles')
  ElMessage.success('历史记录已清空')
}

// 监听并发数变化，动态调整自定义文件名输入框数量
watch(() => fileStore.concurrency, (newConcurrency) => {
  // 根据最大并发数调整自定义文件名数组
  const currentLength = customFilenames.value.length
  if (newConcurrency > currentLength) {
    // 添加空的文件名
    for (let i = currentLength; i < newConcurrency; i++) {
      customFilenames.value.push('')
    }
  } else if (newConcurrency < currentLength) {
    // 移除多余的文件名
    customFilenames.value = customFilenames.value.slice(0, newConcurrency)
  }
}, { immediate: true })

// 方法
const handleFileChange = (_file: any, newFileList: any[]) => {
  fileStore.addFiles(newFileList.map(f => f.raw))
  fileList.value = newFileList
}

const handleExceed = (files: any[], _fileList: any[]) => {
  ElMessage.warning(`最多只能上传 10 个文件，已忽略 ${files.length} 个文件`)
}

const clearFiles = () => {
  fileStore.clearFiles()
  fileList.value = []
  ElMessage.success('已清空文件列表')
}

const getStatusText = (status: string) => {
  const statusMap: Record<string, string> = {
    pending: '等待中',
    processing: '处理中',
    completed: '已完成',
    failed: '失败'
  }
  return statusMap[status] || status
}

const getStatusType = (status: string) => {
  const typeMap: Record<string, string> = {
    '就绪': 'info',
    '处理中': 'primary',
    '已完成': 'success',
    '部分失败': 'warning',
    '失败': 'danger'
  }
  return typeMap[status] || 'info'
}

const getProgressStatus = (status: string) => {
  switch (status) {
    case 'completed': return 'success'
    case 'failed': return 'exception'
    default: return undefined
  }
}

const getCurrentStep = (progress: number) => {
  return Math.floor(progress / 20)
}

const progressFormat = (percentage: number | string) => {
  return `${percentage}%`
}

const progressColors = [
  { color: '#f56c6c', percentage: 20 },
  { color: '#e6a23c', percentage: 40 },
  { color: '#5cb87a', percentage: 60 },
  { color: '#1989fa', percentage: 80 },
  { color: '#6f7ad3', percentage: 100 }
]

// WebSocket 连接
const setupWebSocket = () => {
  const wsUrl = `ws://${window.location.host}/api/ws/progress`
  ws.value = new WebSocket(wsUrl)
  
  ws.value.onopen = () => {
    addLog('WebSocket 连接已建立', 'success')
  }
  
  ws.value.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data)
      handleWebSocketMessage(data)
    } catch (error) {
      console.error('WebSocket message error:', error)
    }
  }
  
  ws.value.onclose = () => {
    addLog('WebSocket 连接已关闭', 'warning')
  }
  
  ws.value.onerror = (error) => {
    addLog(`WebSocket 错误: ${error}`, 'error')
  }
}

const handleWebSocketMessage = (data: any) => {
  console.log('WebSocket message:', data)
  switch (data.type) {
    case 'progress':
      fileStore.updateFileProgress(data.file_id, data.progress)
      break
    case 'status':
      fileStore.updateFileStatus(data.file_id, data.status, data.error)
      break
    case 'result':
      // 添加处理时间戳
      const file = fileStore.files.find(f => f.id === data.file_id)
      if (file) {
        file.result = data.result
        file.processedTime = new Date().toLocaleString()
      }
      break
    case 'log':
      addLog(data.message, data.level || 'info')
      break
  }
}

// 日志处理
const addLog = (message: string, level: string = 'info') => {
  logs.value.push({
    timestamp: new Date().toLocaleTimeString(),
    message,
    level
  })
  
  // 限制日志数量
  if (logs.value.length > 1000) {
    logs.value = logs.value.slice(-500)
  }
}

const clearLogs = () => {
  logs.value = []
}

const openLogWindow = () => {
  // 切换到日志标签页
  activeTab.value = 'logs'
}

// 文件处理
const startProcessing = async () => {
  if (fileList.value.length === 0) {
    ElMessage.warning('请先上传文件')
    return
  }
  
  activeTab.value = 'progress'
  logs.value = [] // 清空日志
  
  try {
    // 使用FormData上传文件
    const formData = new FormData()
    fileList.value.forEach((file) => {
      formData.append('files', file.raw)
    })
    // 只添加与并发数相同数量的自定义文件名
    for (let i = 0; i < fileStore.concurrency; i++) {
      const customName = customFilenames.value[i]?.trim() || ''
      formData.append(`custom_filename_${i}`, customName)
    }
    formData.append('generate_ppt', String(generateOptions.value.includes('generatePPT')))
    formData.append('generate_mindmap', String(generateOptions.value.includes('generateMindmap')))
    formData.append('generate_rag', String(generateOptions.value.includes('generateRAG')))
    formData.append('custom_title', configStore.customTitle)
    formData.append('concurrency', String(fileStore.concurrency))
    
    const response = await fetch('/api/process/batch', {
      method: 'POST',
      body: formData
    })
    
    if (response.ok) {
      ElMessage.success('开始处理文件')
    } else {
      const errorData = await response.json()
      throw new Error(errorData.detail || '处理失败')
    }
  } catch (error) {
    ElMessage.error('处理失败: ' + error)
  }
}

// 文件操作
const openFile = (filePath: string) => {
  const url = convertToUrl(filePath)
  window.open(url, '_blank')
}

const convertToUrl = (filePath: string) => {
  // 移除 storage/ 前缀，因为服务器配置的是 /outputs/
  let cleanedPath = filePath.replace('storage/', '')
  // 对路径中的特殊字符进行URL编码
  const parts = cleanedPath.split('/')
  const encodedParts = parts.map(part => encodeURIComponent(part))
  cleanedPath = encodedParts.join('/')
  return `http://localhost:8001/${cleanedPath}`
}

const navigateToRAG = (_dbPath: string) => {
  router.push('/rag')
}

// 生命周期
onMounted(() => {
  setupWebSocket()
  
  // 如果有文件，切换到进度页面
  if (fileStore.files.length > 0) {
    activeTab.value = 'progress'
  }
})

onBeforeUnmount(() => {
  if (ws.value) {
    ws.value.close()
  }
})

// 监听文件状态变化
watch(() => fileStore.files, (newFiles) => {
  // 如果有正在处理的文件，自动切换到进度页面
  const hasProcessing = newFiles.some(file => file.status === 'processing')
  if (hasProcessing && activeTab.value === 'upload') {
    activeTab.value = 'progress'
  }
}, { deep: true })

// 页面加载时恢复之前的文件记录
onMounted(() => {
  // 从localStorage恢复文件记录
  const savedFiles = localStorage.getItem('processedFiles')
  if (savedFiles) {
    try {
      const files = JSON.parse(savedFiles)
      files.forEach((file: any) => {
        if (!fileStore.files.find(f => f.id === file.id)) {
          fileStore.files.push(file)
        }
      })
    } catch (e) {
      console.error('恢复文件记录失败:', e)
    }
  }
})

// 保存文件记录到localStorage
watch(() => fileStore.files, (newFiles) => {
  // 只保存已完成的文件记录
  const completedFiles = newFiles.filter(file => file.status === 'completed' && file.result)
  if (completedFiles.length > 0) {
    localStorage.setItem('processedFiles', JSON.stringify(completedFiles))
  }
}, { deep: true })
</script>

<style scoped>
.process {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.upload-section {
  text-align: center;
  padding: 20px;
}

.button-group {
  margin-top: 20px;
  text-align: center;
}

.config-section {
  padding: 20px;
}

.slider-value {
  margin-left: 10px;
  color: #666;
}

.progress-section {
  padding: 20px;
}

.overall-progress {
  margin-bottom: 30px;
}

.overall-progress h3 {
  margin-bottom: 15px;
  color: #2c3e50;
}

.progress-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 10px;
}

.detailed-progress {
  margin-top: 30px;
}

.detailed-progress h3 {
  margin-bottom: 15px;
  color: #2c3e50;
}

.file-progress-list {
  margin-top: 20px;
}

.file-progress-card {
  margin-bottom: 15px;
}

.file-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.file-name {
  font-weight: bold;
  color: #2c3e50;
}

.step-indicators {
  display: flex;
  justify-content: space-between;
  margin: 15px 0;
}

.step-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  opacity: 0.5;
  transition: opacity 0.3s;
}

.step-item.active {
  opacity: 1;
}

.step-number {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: #e0e0e0;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 5px;
  font-size: 12px;
  font-weight: bold;
}

.step-item.active .step-number {
  background: #409eff;
  color: white;
}

.step-name {
  font-size: 12px;
  color: #666;
}

.file-error {
  margin-top: 10px;
}

.file-result {
  margin-top: 15px;
}

.file-result h4 {
  margin-bottom: 10px;
  color: #2c3e50;
}

.result-files {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.result-button {
  margin-right: 5px;
}

.logs-section {
  padding: 20px;
}

.logs-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.logs-container {
  height: 400px;
  overflow-y: auto;
  border: 1px solid #e0e0e0;
  border-radius: 4px;
  padding: 10px;
  background: #f8f9fa;
}

.log-entry {
  margin: 5px 0;
  padding: 5px 10px;
  border-radius: 4px;
  font-family: monospace;
  font-size: 12px;
}

.log-entry.info {
  background: #e6f7ff;
  color: #1890ff;
}

.log-entry.success {
  background: #f6ffed;
  color: #52c41a;
}

.log-entry.warning {
  background: #fffbe6;
  color: #faad14;
}

.log-entry.error {
  background: #fff2f0;
  color: #ff4d4f;
}

.log-timestamp {
  font-weight: bold;
  margin-right: 10px;
}

.logs-empty {
  text-align: center;
  color: #999;
  padding: 20px;
}

.empty-state {
  text-align: center;
  padding: 40px;
}

.history-section {
  padding: 20px;
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.history-header h3 {
  margin: 0;
  color: #2c3e50;
}

.history-list {
  margin-top: 20px;
}

.history-card {
  margin-bottom: 15px;
}

.history-file-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.history-file-meta {
  display: flex;
  gap: 20px;
  margin-bottom: 15px;
  color: #666;
  font-size: 14px;
}

.history-file-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.history-empty {
  text-align: center;
  padding: 40px;
}

@media (max-width: 768px) {
  .process {
    padding: 10px;
  }
  
  .step-indicators {
    flex-direction: column;
    align-items: center;
  }
  
  .step-item {
    margin-bottom: 10px;
  }
  
  .result-files {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>