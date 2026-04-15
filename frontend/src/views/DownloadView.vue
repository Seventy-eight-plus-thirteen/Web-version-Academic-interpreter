<template>
  <div class="download">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>批量下载</span>
        </div>
      </template>
      
      <div v-if="fileStore.files.length === 0" class="empty-state">
        <el-empty description="暂无处理结果" />
        <el-button type="primary" @click="navigateToProcess">
          开始处理文件
        </el-button>
      </div>
      
      <div v-else class="download-section">
        <div class="batch-download">
          <h3>批量下载选项</h3>
          <el-checkbox-group v-model="batchDownloadOptions">
            <el-checkbox label="notes">笔记文件</el-checkbox>
            <el-checkbox label="ppts">PPT 文件</el-checkbox>
            <el-checkbox label="mindmaps">思维导图</el-checkbox>
          </el-checkbox-group>
          <el-button type="primary" @click="batchDownload" :disabled="batchDownloadOptions.length === 0">
            <el-icon><Download /></el-icon>
            打包下载选中文件
          </el-button>
        </div>
        
        <div class="file-list">
          <h3>文件列表</h3>
          <el-card v-for="file in completedFiles" :key="file.id" class="file-card">
            <template #header>
              <div class="file-header">
                <span>{{ file.name }}</span>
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
            
            <div v-else-if="file.result" class="file-downloads">
              <el-list>
                <el-list-item v-if="file.result.note_file">
                  <el-button type="primary" link @click="downloadFile(file.result.note_file)">
                    <el-icon><Document /></el-icon>
                    笔记文件
                  </el-button>
                </el-list-item>
                <el-list-item v-if="file.result.ppt_file">
                  <el-button type="primary" link @click="downloadFile(file.result.ppt_file)">
                    <el-icon><Present /></el-icon>
                    PPT 文件
                  </el-button>
                </el-list-item>
                <el-list-item v-if="file.result.mindmap_file">
                  <el-button type="primary" link @click="downloadFile(file.result.mindmap_file)">
                    <el-icon><Document /></el-icon>
                    思维导图
                  </el-button>
                </el-list-item>
              </el-list>
            </div>
          </el-card>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { Download, Document, Present } from '@element-plus/icons-vue'
import { useFileStore } from '../stores'

const fileStore = useFileStore()
const router = useRouter()

const batchDownloadOptions = ref(['notes', 'ppts', 'mindmaps'])

// 计算属性
const completedFiles = computed(() => {
  return fileStore.files.filter(file => file.status === 'completed')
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
  if (filePath.startsWith('outputs/')) {
    return `http://localhost:8001/outputs/${filePath.replace('outputs/', '')}`
  }
  return filePath
}

const downloadFile = (filePath: string) => {
  const url = convertToUrl(filePath)
  const link = document.createElement('a')
  link.href = url
  link.download = filePath.split('/').pop() || 'file'
  link.click()
}

const batchDownload = () => {
  // 这里可以实现打包下载功能
  // 目前只是模拟
  console.log('批量下载:', batchDownloadOptions.value)
  alert('批量下载功能开发中...')
}
</script>

<style scoped>
.download {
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

.download-section {
  padding: 20px 0;
}

.batch-download {
  margin-bottom: 30px;
  padding: 20px;
  background-color: #f9f9f9;
  border-radius: 8px;
}

.batch-download h3 {
  margin-bottom: 15px;
  color: #333;
}

.file-list {
  margin-top: 30px;
}

.file-list h3 {
  margin-bottom: 15px;
  color: #333;
}

.file-card {
  margin-bottom: 15px;
}

.file-header {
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

.error-message {
  margin-bottom: 15px;
}

.file-downloads {
  padding: 10px 0;
}
</style>