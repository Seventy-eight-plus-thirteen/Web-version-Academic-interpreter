<template>
  <div class="result">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>处理结果</span>
        </div>
      </template>
      
      <div v-if="fileStore.files.length === 0" class="empty-state">
        <el-empty description="暂无处理结果" />
        <el-button type="primary" @click="navigateToProcess">
          开始处理文件
        </el-button>
      </div>
      
      <div v-else class="result-list">
        <el-tabs type="border-card">
          <el-tab-pane v-for="file in completedFiles" :key="file.id" :label="file.name">
            <div class="file-result">
              <el-card class="result-card">
                <template #header>
                  <div class="result-header">
                    <span>处理结果</span>
                    <span :class="['status-badge', file.status]">{{ getStatusText(file.status) }}</span>
                  </div>
                </template>
                
                <div v-if="file.error" class="error-message">
                  <el-alert
                    :title="'处理失败'"
                    :description="file.error"
                    type="error"
                    show-icon
                  />
                </div>
                
                <div v-else-if="file.result" class="result-content">
                  <h3>生成文件</h3>
                  <el-list>
                    <el-list-item v-if="file.result.note_file">
                      <el-button type="primary" link @click="openFile(file.result.note_file)">
                        <el-icon><Document /></el-icon>
                        笔记文件
                      </el-button>
                    </el-list-item>
                    <el-list-item v-if="file.result.ppt_file">
                      <el-button type="primary" link @click="openFile(file.result.ppt_file)">
                        <el-icon><Present /></el-icon>
                        PPT 文件
                      </el-button>
                      <el-button type="success" @click="previewPPT(file.result.ppt_file)">
                        <el-icon><View /></el-icon>
                        预览
                      </el-button>
                    </el-list-item>
                    <el-list-item v-if="file.result.mindmap_file">
                      <el-button type="primary" link @click="openFile(file.result.mindmap_file)">
                        <el-icon><Document /></el-icon>
                        思维导图
                      </el-button>
                      <el-button type="success" @click="previewMindmap(file.result.mindmap_file)">
                        <el-icon><View /></el-icon>
                        预览
                      </el-button>
                      <el-button type="info" link @click="copyMindmapUrl(file.result.mindmap_file)">
                        <el-icon><Link /></el-icon>
                        复制地址
                      </el-button>
                      <el-tooltip :content="convertToUrl(file.result.mindmap_file)" placement="top">
                        <span class="mindmap-url">{{ convertToUrl(file.result.mindmap_file) }}</span>
                      </el-tooltip>
                    </el-list-item>
                    <el-list-item v-if="file.result.rag_db">
                      <el-button type="primary" link @click="navigateToRAG(file.result.rag_db)">
                        <el-icon><ChatDotRound /></el-icon>
                        RAG 问答
                      </el-button>
                    </el-list-item>
                  </el-list>
                </div>
              </el-card>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </el-card>
    
    <!-- PPT 预览对话框 -->
    <el-dialog v-model="pptPreviewVisible" title="PPT 预览" width="80%">
      <div class="ppt-preview">
        <iframe :src="pptPreviewUrl" frameborder="0" width="100%" height="600px"></iframe>
      </div>
    </el-dialog>
    
    <!-- 思维导图预览对话框 -->
    <el-dialog v-model="mindmapPreviewVisible" title="思维导图预览" width="80%">
      <div class="mindmap-preview">
        <iframe :src="mindmapPreviewUrl" frameborder="0" width="100%" height="600px"></iframe>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { Document, Present, View, ChatDotRound, Link } from '@element-plus/icons-vue'
import { useFileStore } from '../stores'

const fileStore = useFileStore()
const router = useRouter()

const pptPreviewVisible = ref(false)
const mindmapPreviewVisible = ref(false)
const pptPreviewUrl = ref('')
const mindmapPreviewUrl = ref('')

// 计算属性
const completedFiles = computed(() => {
  return fileStore.files.filter(file => file.status === 'completed' || file.status === 'failed')
})

// 方法
const navigateToProcess = () => {
  router.push('/process')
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

const convertToUrl = (filePath: string): string => {
  // 将本地文件路径转换为 HTTP URL
  if (filePath.includes('storage/outputs/')) {
    // 处理绝对路径
    const relativePath = filePath.split('storage/outputs/')[1]
    return `http://localhost:8001/outputs/${relativePath}`
  } else if (filePath.startsWith('outputs/')) {
    return `http://localhost:8001/outputs/${filePath.replace('outputs/', '')}`
  }
  return filePath
}

const openFile = (filePath: string) => {
  const url = convertToUrl(filePath)
  window.open(url, '_blank')
}

const previewPPT = (filePath: string) => {
  const url = convertToUrl(filePath)
  pptPreviewUrl.value = url
  pptPreviewVisible.value = true
}

const previewMindmap = (filePath: string) => {
  const url = convertToUrl(filePath)
  mindmapPreviewUrl.value = url
  mindmapPreviewVisible.value = true
}

const navigateToRAG = (ragDbPath: string) => {
  // 这里可以跳转到 RAG 问答页面，并传递数据库路径
  router.push({
    path: '/process',
    query: { ragDbPath }
  })
}

const copyMindmapUrl = (filePath: string) => {
  const url = convertToUrl(filePath)
  navigator.clipboard.writeText(url).then(() => {
    // 可以添加一个提示，告知用户复制成功
    alert('思维导图地址已复制到剪贴板')
  }).catch(err => {
    console.error('复制失败:', err)
  })
}
</script>

<style scoped>
.result {
  max-width: 1000px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.empty-state {
  text-align: center;
  padding: 40px 0;
}

.result-list {
  margin-top: 20px;
}

.file-result {
  margin-bottom: 20px;
}

.result-card {
  margin-bottom: 20px;
}

.result-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.status-badge {
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 12px;
}

.status-badge.completed {
  background-color: #f6ffed;
  color: #52c41a;
}

.status-badge.failed {
  background-color: #fff2f0;
  color: #ff4d4f;
}

.error-message {
  margin-bottom: 20px;
}

.result-content {
  padding: 10px 0;
}

.result-content h3 {
  margin-bottom: 15px;
  color: #333;
}

.ppt-preview,
.mindmap-preview {
  padding: 10px 0;
}

.ppt-preview iframe,
.mindmap-preview iframe {
  border-radius: 4px;
}

.mindmap-url {
  margin-left: 10px;
  font-size: 12px;
  color: #606266;
  word-break: break-all;
  max-width: 300px;
  display: inline-block;
  vertical-align: middle;
}
</style>