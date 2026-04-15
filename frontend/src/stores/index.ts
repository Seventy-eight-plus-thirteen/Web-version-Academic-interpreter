import { defineStore } from 'pinia'

export interface FileItem {
  id: string
  name: string
  size: number
  progress: number
  status: 'pending' | 'processing' | 'completed' | 'failed'
  error?: string
  result?: {
    note_file?: string
    ppt_file?: string
    mindmap_file?: string
    rag_db?: string
  }
  processedTime?: string
}

export interface Task {
  id: string
  fileId: string
  status: 'pending' | 'processing' | 'completed' | 'failed'
  progress: number
  error?: string
}

export const useFileStore = defineStore('file', {
  state: () => ({
    files: [] as FileItem[],
    tasks: [] as Task[],
    currentTaskId: null as string | null,
    isProcessing: false,
    concurrency: 2
  }),
  getters: {
    totalFiles: (state) => state.files.length,
    completedFiles: (state) => state.files.filter(file => file.status === 'completed').length,
    failedFiles: (state) => state.files.filter(file => file.status === 'failed').length,
    pendingFiles: (state) => state.files.filter(file => file.status === 'pending').length,
    processingFiles: (state) => state.files.filter(file => file.status === 'processing').length,
    overallProgress: (state) => {
      if (state.files.length === 0) return 0
      const totalProgress = state.files.reduce((sum, file) => sum + file.progress, 0)
      return Math.round(totalProgress / state.files.length)
    }
  },
  actions: {
    addFile(file: File) {
      const newFile: FileItem = {
        id: file.name, // 使用文件名作为ID，确保前后端一致
        name: file.name,
        size: file.size,
        progress: 0,
        status: 'pending'
      }
      this.files.push(newFile)
      return newFile.id
    },
    addFiles(files: File[]) {
      return files.map(file => this.addFile(file))
    },
    removeFile(fileId: string) {
      const index = this.files.findIndex(file => file.id === fileId)
      if (index !== -1) {
        this.files.splice(index, 1)
      }
    },
    clearFiles() {
      this.files = []
      this.tasks = []
      this.currentTaskId = null
      this.isProcessing = false
    },
    updateFileStatus(fileId: string, status: FileItem['status'], error?: string) {
      const file = this.files.find(file => file.id === fileId)
      if (file) {
        file.status = status
        if (error) {
          file.error = error
        }
      }
    },
    updateFileProgress(fileId: string, progress: number) {
      const file = this.files.find(file => file.id === fileId)
      if (file) {
        file.progress = progress
      }
    },
    updateFileResult(fileId: string, result: FileItem['result']) {
      const file = this.files.find(file => file.id === fileId)
      if (file) {
        file.result = result
      }
    },
    addTask(task: Task) {
      this.tasks.push(task)
    },
    updateTaskStatus(taskId: string, status: Task['status'], progress?: number, error?: string) {
      const task = this.tasks.find(task => task.id === taskId)
      if (task) {
        task.status = status
        if (progress !== undefined) {
          task.progress = progress
        }
        if (error) {
          task.error = error
        }
      }
    },
    setCurrentTask(taskId: string | null) {
      this.currentTaskId = taskId
    },
    setProcessing(isProcessing: boolean) {
      this.isProcessing = isProcessing
    },
    setConcurrency(concurrency: number) {
      this.concurrency = concurrency
    }
  }
})

export const useConfigStore = defineStore('config', {
  state: () => ({
    ocrProvider: 'local',
    ocrApiKey: '',
    llmProvider: 'openai',
    llmApiKey: '',
    pptProvider: 'kimi',
    pptApiKey: '',
    generatePPT: true,
    generateMindmap: true,
    generateRAG: true,
    customTitle: ''
  }),
  actions: {
    updateConfig(config: Partial<ReturnType<typeof useConfigStore>['$state']>) {
      Object.assign(this, config)
    },
    resetConfig() {
      this.ocrProvider = 'local'
      this.ocrApiKey = ''
      this.llmProvider = 'openai'
      this.llmApiKey = ''
      this.pptProvider = 'kimi'
      this.pptApiKey = ''
      this.generatePPT = true
      this.generateMindmap = true
      this.generateRAG = true
      this.customTitle = ''
    }
  }
})