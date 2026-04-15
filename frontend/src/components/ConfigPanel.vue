<template>
  <div class="config-panel">
    <!-- 配置对话框 -->
    <el-dialog
      :model-value="modelValue"
      @update:model-value="$emit('update:modelValue', $event)"
      title="API配置管理"
      width="800px"
      :close-on-click-modal="false"
    >
      <el-tabs v-model="activeTab" class="config-tabs">
        <!-- 笔记生成配置 -->
        <el-tab-pane label="笔记生成" name="note">
          <el-form :model="config.note_generator" label-width="120px">
            <el-form-item label="提供商">
              <el-select v-model="config.note_generator.provider" @change="saveConfig">
                <el-option 
                  v-for="provider in llmProviders" 
                  :key="provider.value" 
                  :label="provider.label" 
                  :value="provider.value"
                />
              </el-select>
            </el-form-item>
            <el-form-item label="模型">
              <el-input v-model="config.note_generator.model" @change="saveConfig" />
            </el-form-item>
            <el-form-item label="API密钥">
              <el-input 
                v-model="config.note_generator.api_key" 
                type="password" 
                show-password
                @change="saveConfig"
              />
            </el-form-item>
            <el-form-item label="基础URL">
              <el-input v-model="config.note_generator.base_url" @change="saveConfig" />
            </el-form-item>
            <el-form-item label="温度">
              <el-slider v-model="config.note_generator.temperature" :min="0" :max="2" :step="0.1" @change="saveConfig" />
            </el-form-item>
            <el-form-item label="最大token">
              <el-input-number v-model="config.note_generator.max_tokens" :min="100" :max="8000" @change="saveConfig" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="testModuleConnection('note_generator')" :loading="testingStates.note_generator">
                <el-icon><Connection /></el-icon>
                测试连接
              </el-button>
              <span v-if="testResults.note_generator" :class="testResults.note_generator.success ? 'success-text' : 'error-text'">
                {{ testResults.note_generator.message }}
              </span>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- RAG配置 -->
        <el-tab-pane label="RAG构建" name="rag">
          <el-form :model="config.rag_builder" label-width="120px">
            <el-form-item label="提供商">
              <el-select v-model="config.rag_builder.provider" @change="saveConfig">
                <el-option 
                  v-for="provider in llmProviders" 
                  :key="provider.value" 
                  :label="provider.label" 
                  :value="provider.value"
                />
              </el-select>
            </el-form-item>
            <el-form-item label="模型">
              <el-input v-model="config.rag_builder.model" @change="saveConfig" />
            </el-form-item>
            <el-form-item label="API密钥">
              <el-input 
                v-model="config.rag_builder.api_key" 
                type="password" 
                show-password
                @change="saveConfig"
              />
            </el-form-item>
            <el-form-item label="基础URL">
              <el-input v-model="config.rag_builder.base_url" @change="saveConfig" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="testModuleConnection('rag_builder')" :loading="testingStates.rag_builder">
                <el-icon><Connection /></el-icon>
                测试连接
              </el-button>
              <span v-if="testResults.rag_builder" :class="testResults.rag_builder.success ? 'success-text' : 'error-text'">
                {{ testResults.rag_builder.message }}
              </span>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 思维导图配置 -->
        <el-tab-pane label="思维导图" name="mindmap">
          <el-form :model="config.mindmap_generator" label-width="120px">
            <el-form-item label="提供商">
              <el-select v-model="config.mindmap_generator.provider" @change="saveConfig">
                <el-option 
                  v-for="provider in llmProviders" 
                  :key="provider.value" 
                  :label="provider.label" 
                  :value="provider.value"
                />
              </el-select>
            </el-form-item>
            <el-form-item label="模型">
              <el-input v-model="config.mindmap_generator.model" @change="saveConfig" />
            </el-form-item>
            <el-form-item label="API密钥">
              <el-input 
                v-model="config.mindmap_generator.api_key" 
                type="password" 
                show-password
                @change="saveConfig"
              />
            </el-form-item>
            <el-form-item label="基础URL">
              <el-input v-model="config.mindmap_generator.base_url" @change="saveConfig" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="testModuleConnection('mindmap_generator')" :loading="testingStates.mindmap_generator">
                <el-icon><Connection /></el-icon>
                测试连接
              </el-button>
              <span v-if="testResults.mindmap_generator" :class="testResults.mindmap_generator.success ? 'success-text' : 'error-text'">
                {{ testResults.mindmap_generator.message }}
              </span>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- PPT配置 -->
        <el-tab-pane label="PPT生成" name="ppt">
          <el-form :model="config.ppt_generator" label-width="120px">
            <el-form-item label="提供商">
              <el-select v-model="config.ppt_generator.provider" @change="saveConfig">
                <el-option 
                  v-for="provider in pptProviders" 
                  :key="provider.value" 
                  :label="provider.label" 
                  :value="provider.value"
                />
              </el-select>
            </el-form-item>
            <el-form-item label="自动打开浏览器">
              <el-switch v-model="config.ppt_generator.auto_open_browser" @change="saveConfig" />
            </el-form-item>
            <el-form-item label="自动复制提示词">
              <el-switch v-model="config.ppt_generator.auto_copy_prompt" @change="saveConfig" />
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- OCR配置 -->
        <el-tab-pane label="OCR配置" name="ocr">
          <el-form :model="config.ocr" label-width="120px">
            <el-form-item label="提供商">
              <el-select v-model="config.ocr.provider" @change="saveConfig">
                <el-option 
                  v-for="provider in ocrProviders" 
                  :key="provider.value" 
                  :label="provider.label" 
                  :value="provider.value"
                />
              </el-select>
            </el-form-item>
            <el-form-item label="API密钥">
              <el-input 
                v-model="config.ocr.api_key" 
                type="password" 
                show-password
                @change="saveConfig"
              />
            </el-form-item>
            <el-form-item label="基础URL">
              <el-input v-model="config.ocr.base_url" @change="saveConfig" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="testModuleConnection('ocr')" :loading="testingStates.ocr">
                <el-icon><Connection /></el-icon>
                测试连接
              </el-button>
              <span v-if="testResults.ocr" :class="testResults.ocr.success ? 'success-text' : 'error-text'">
                {{ testResults.ocr.message }}
              </span>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 预设配置 -->
        <el-tab-pane label="预设配置" name="presets">
          <div class="preset-buttons">
            <el-button type="primary" @click="applyPreset('openai')">OpenAI 官方</el-button>
            <el-button type="success" @click="applyPreset('kimi')">Kimi 官方</el-button>
            <el-button type="warning" @click="applyPreset('zhipu')">智谱AI 官方</el-button>
            <el-button type="danger" @click="applyPreset('deepseek')">DeepSeek 官方</el-button>
            <el-button type="info" @click="applyPreset('baidu')">百度千帆</el-button>
            <el-button type="primary" @click="applyPreset('alibaba')">阿里云百炼</el-button>
            <el-button @click="applyPreset('custom')">自定义中转站</el-button>
          </div>
        </el-tab-pane>
      </el-tabs>

      <template #footer>
        <el-button @click="emit('update:modelValue', false)">关闭</el-button>
        <el-button type="primary" @click="testConnection">测试连接</el-button>
        <el-button type="success" @click="exportConfig">导出配置</el-button>
        <el-button type="warning" @click="importConfig">导入配置</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { reactive, onMounted, ref } from 'vue'
import { Connection } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

interface ModuleConfig {
  provider: string
  model: string
  api_key: string
  base_url?: string
  temperature?: number
  max_tokens?: number
  extra_params?: Record<string, any>
}

interface PPTConfig {
  provider: string
  auto_open_browser: boolean
  auto_copy_prompt: boolean
  api_key?: string
  base_url?: string
  extra_params?: Record<string, any>
}

interface OCRConfig {
  provider: string
  api_key: string
  base_url?: string
  extra_params?: Record<string, any>
}

interface AppConfig {
  note_generator: ModuleConfig
  rag_builder: ModuleConfig
  mindmap_generator: ModuleConfig
  ppt_generator: PPTConfig
  ocr: OCRConfig
}

const props = defineProps<{
  modelValue: boolean
}>()

const emit = defineEmits<{
  'update:modelValue': [value: boolean]
}>()

const activeTab = ref('note')

// 测试状态
const testingStates = reactive({
  note_generator: false,
  rag_builder: false,
  mindmap_generator: false,
  ocr: false
})

// 测试结果
const testResults = reactive({
  note_generator: null as { success: boolean; message: string } | null,
  rag_builder: null as { success: boolean; message: string } | null,
  mindmap_generator: null as { success: boolean; message: string } | null,
  ocr: null as { success: boolean; message: string } | null
})

const config = reactive<AppConfig>({
  note_generator: {
    provider: 'openai',
    model: 'gpt-4',
    api_key: '',
    base_url: '',
    temperature: 0.7,
    max_tokens: 4096,
    extra_params: {}
  },
  rag_builder: {
    provider: 'openai',
    model: 'gpt-4',
    api_key: '',
    base_url: '',
    extra_params: {}
  },
  mindmap_generator: {
    provider: 'openai',
    model: 'gpt-4',
    api_key: '',
    base_url: '',
    extra_params: {}
  },
  ppt_generator: {
    provider: 'kimi',
    auto_open_browser: true,
    auto_copy_prompt: true,
    api_key: '',
    base_url: '',
    extra_params: {}
  },
  ocr: {
    provider: 'local',
    api_key: '',
    base_url: '',
    extra_params: {}
  }
})

const llmProviders = [
  { value: 'openai', label: 'OpenAI' },
  { value: 'anthropic', label: 'Anthropic' },
  { value: 'baidu', label: '百度千帆' },
  { value: 'alibaba', label: '阿里云百炼' },
  { value: 'zhipu', label: '智谱AI' },
  { value: 'deepseek', label: 'DeepSeek' },
  { value: 'kimi', label: 'Kimi' },
  { value: 'ollama', label: 'Ollama本地' },
  { value: 'custom', label: '自定义中转站' }
]

const pptProviders = [
  { value: 'kimi', label: 'Kimi PPT助手' },
  { value: 'gamma', label: 'Gamma' },
  { value: 'canva', label: 'Canva' },
  { value: 'beautiful_ai', label: 'Beautiful.ai' },
  { value: 'local_html', label: '本地HTML' }
]

const ocrProviders = [
  { value: 'local', label: '本地解析' },
  { value: 'zhipu', label: '智谱AI OCR' },
  { value: 'baidu', label: '百度OCR' },
  { value: 'tencent', label: '腾讯云OCR' },
  { value: 'custom', label: '自定义OCR' }
]

const presets = {
  openai: {
    note_generator: { provider: 'openai', model: 'gpt-4', base_url: 'https://api.openai.com/v1' },
    rag_builder: { provider: 'openai', model: 'gpt-4', base_url: 'https://api.openai.com/v1' },
    mindmap_generator: { provider: 'openai', model: 'gpt-4', base_url: 'https://api.openai.com/v1' }
  },
  kimi: {
    note_generator: { provider: 'kimi', model: 'kimi-latest', base_url: 'https://api.moonshot.cn/v1' },
    rag_builder: { provider: 'kimi', model: 'kimi-latest', base_url: 'https://api.moonshot.cn/v1' },
    mindmap_generator: { provider: 'kimi', model: 'kimi-latest', base_url: 'https://api.moonshot.cn/v1' }
  },
  zhipu: {
    note_generator: { provider: 'zhipu', model: 'glm-4', base_url: 'https://open.bigmodel.cn/api/paas/v4' },
    rag_builder: { provider: 'zhipu', model: 'glm-4', base_url: 'https://open.bigmodel.cn/api/paas/v4' },
    mindmap_generator: { provider: 'zhipu', model: 'glm-4', base_url: 'https://open.bigmodel.cn/api/paas/v4' }
  },
  deepseek: {
    note_generator: { provider: 'deepseek', model: 'deepseek-chat', base_url: 'https://api.deepseek.com/v1' },
    rag_builder: { provider: 'deepseek', model: 'deepseek-chat', base_url: 'https://api.deepseek.com/v1' },
    mindmap_generator: { provider: 'deepseek', model: 'deepseek-chat', base_url: 'https://api.deepseek.com/v1' }
  },
  baidu: {
    note_generator: { provider: 'baidu', model: 'ERNIE-Bot-4', base_url: 'https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat' },
    rag_builder: { provider: 'baidu', model: 'ERNIE-Bot-4', base_url: 'https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat' },
    mindmap_generator: { provider: 'baidu', model: 'ERNIE-Bot-4', base_url: 'https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat' }
  },
  alibaba: {
    note_generator: { provider: 'alibaba', model: 'qwen-max', base_url: 'https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation' },
    rag_builder: { provider: 'alibaba', model: 'qwen-max', base_url: 'https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation' },
    mindmap_generator: { provider: 'alibaba', model: 'qwen-max', base_url: 'https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation' }
  },
  custom: {
    note_generator: { provider: 'custom', model: 'gpt-4', base_url: '' },
    rag_builder: { provider: 'custom', model: 'gpt-4', base_url: '' },
    mindmap_generator: { provider: 'custom', model: 'gpt-4', base_url: '' }
  }
}

// 加载配置
const loadConfig = async () => {
  try {
    const response = await fetch('/api/config')
    if (response.ok) {
      const data = await response.json()
      Object.assign(config, data)
    }
  } catch (error) {
    console.error('加载配置失败:', error)
  }
}

// 保存配置
const saveConfig = async () => {
  try {
    const response = await fetch('/api/config', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(config)
    })
    
    if (response.ok) {
      ElMessage.success('配置已保存')
    } else {
      ElMessage.error('保存配置失败')
    }
  } catch (error) {
    console.error('保存配置失败:', error)
    ElMessage.error('保存配置失败')
  }
}

// 测试连接
const testConnection = async () => {
  try {
    const response = await fetch('/api/config/test', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(config)
    })
    
    const result = await response.json()
    if (result.success) {
      ElMessage.success('连接测试成功')
    } else {
      ElMessage.error(`连接测试失败: ${result.message}`)
    }
  } catch (error) {
    ElMessage.error('连接测试失败')
  }
}

// 应用预设配置
const applyPreset = (presetName: keyof typeof presets) => {
  const preset = presets[presetName]
  Object.assign(config.note_generator, preset.note_generator)
  Object.assign(config.rag_builder, preset.rag_builder)
  Object.assign(config.mindmap_generator, preset.mindmap_generator)
  saveConfig()
  ElMessage.success(`已应用 ${presetName} 预设配置`)
}

// 导出配置
const exportConfig = () => {
  const dataStr = JSON.stringify(config, null, 2)
  const dataUri = 'data:application/json;charset=utf-8,'+ encodeURIComponent(dataStr)
  const exportFileDefaultName = 'paper-to-ppt-config.json'
  const linkElement = document.createElement('a')
  linkElement.setAttribute('href', dataUri)
  linkElement.setAttribute('download', exportFileDefaultName)
  linkElement.click()
}

// 测试单个模块连接
const testModuleConnection = async (moduleName: keyof typeof testingStates) => {
  testingStates[moduleName] = true
  testResults[moduleName] = null

  try {
    let testData = {}
    
    // 根据模块类型准备测试数据
    if (moduleName === 'ocr') {
      testData = {
        module: moduleName,
        config: config.ocr
      }
    } else {
      testData = {
        module: moduleName,
        config: config[moduleName as keyof typeof config]
      }
    }

    const response = await fetch('/api/config/test-module', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(testData)
    })

    const result = await response.json()
    
    if (result.success) {
      testResults[moduleName] = {
        success: true,
        message: result.message || '连接成功'
      }
      ElMessage.success(`${getModuleDisplayName(moduleName)} 连接成功`)
    } else {
      testResults[moduleName] = {
        success: false,
        message: result.message || '连接失败'
      }
      ElMessage.error(`${getModuleDisplayName(moduleName)} 连接失败: ${result.message}`)
    }
  } catch (error) {
    testResults[moduleName] = {
      success: false,
      message: '网络错误或服务器无响应'
    }
    ElMessage.error(`${getModuleDisplayName(moduleName)} 测试失败: 网络错误`)
  } finally {
    testingStates[moduleName] = false
  }
}

// 获取模块显示名称
const getModuleDisplayName = (moduleName: string) => {
  const displayNames: Record<string, string> = {
    note_generator: '笔记生成',
    rag_builder: 'RAG构建',
    mindmap_generator: '思维导图',
    ocr: 'OCR识别'
  }
  return displayNames[moduleName] || moduleName
}

// 导入配置
const importConfig = () => {
  const input = document.createElement('input')
  input.type = 'file'
  input.accept = '.json'
  input.onchange = (e) => {
    const file = (e.target as HTMLInputElement).files?.[0]
    if (file) {
      const reader = new FileReader()
      reader.onload = (e) => {
        try {
          const importedConfig = JSON.parse(e.target?.result as string)
          Object.assign(config, importedConfig)
          saveConfig()
          ElMessage.success('配置导入成功')
        } catch (error) {
          ElMessage.error('配置文件格式错误')
        }
      }
      reader.readAsText(file)
    }
  }
  input.click()
}

onMounted(() => {
  loadConfig()
})

// 暴露配置给父组件
defineExpose({
  config
})
</script>

<style scoped>
.config-panel {
  position: fixed;
  top: 20px;
  right: 20px;
  z-index: 1000;
}

.config-btn {
  width: 50px;
  height: 50px;
  font-size: 20px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.config-tabs {
  min-height: 400px;
}

.preset-buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  justify-content: center;
}

.preset-buttons .el-button {
  margin: 5px;
}

.success-text {
  color: #67c23a;
  margin-left: 10px;
  font-size: 14px;
}

.error-text {
  color: #f56c6c;
  margin-left: 10px;
  font-size: 14px;
}
</style>