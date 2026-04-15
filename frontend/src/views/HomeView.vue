<template>
  <div class="home">
    <el-card class="welcome-card">
      <template #header>
        <div class="card-header">
          <span>欢迎使用学术论文智能解析与演示系统</span>
        </div>
      </template>
      <div class="welcome-content">
        <div class="intro">
          <h2>系统功能</h2>
          <el-row :gutter="20">
            <el-col :span="8">
              <el-card class="feature-card">
                <div class="feature-icon">📄</div>
                <h3>PDF解析</h3>
                <p>支持批量上传多篇学术论文PDF文件，并发处理提取文本和图片内容。</p>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card class="feature-card">
                <div class="feature-icon">🧠</div>
                <h3>智能分析</h3>
                <p>基于RAG技术智能总结论文要点，识别关键贡献、方法和实验结果。</p>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card class="feature-card">
                <div class="feature-icon">🎞️</div>
                <h3>PPT生成</h3>
                <p>自动生成结构化的PPT演示文稿，包含标题、要点和相关图片。</p>
              </el-card>
            </el-col>
          </el-row>
          <el-row :gutter="20" style="margin-top: 20px;">
            <el-col :span="8">
              <el-card class="feature-card">
                <div class="feature-icon">🌳</div>
                <h3>思维导图</h3>
                <p>生成结构化思维导图，展示论文的核心概念和关系。</p>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card class="feature-card">
                <div class="feature-icon">🔍</div>
                <h3>RAG问答</h3>
                <p>基于构建的知识库，支持自然语言查询论文内容。</p>
              </el-card>
            </el-col>
            <el-col :span="8">
              <el-card class="feature-card">
                <div class="feature-icon">⚡</div>
                <h3>并发处理</h3>
                <p>多篇论文并行处理，提高系统效率和响应速度。</p>
              </el-card>
            </el-col>
          </el-row>
        </div>
        <div class="action">
          <el-button type="primary" size="large" @click="navigateToProcess">
            开始处理文件
          </el-button>
        </div>
      </div>
    </el-card>
    <el-card class="usage-card" style="margin-top: 20px;">
      <template #header>
        <div class="card-header">
          <span>使用流程</span>
        </div>
      </template>
      <div class="usage-steps">
        <el-steps :active="0" finish-status="success">
          <el-step title="上传文件" description="批量上传多篇PDF论文文件"></el-step>
          <el-step title="配置选项" description="选择LLM提供商和生成选项"></el-step>
          <el-step title="开始处理" description="系统并发处理文件"></el-step>
          <el-step title="查看结果" description="预览生成的PPT和思维导图"></el-step>
          <el-step title="下载文件" description="批量下载生成的文件"></el-step>
        </el-steps>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'

const router = useRouter()

const navigateToProcess = () => {
  router.push('/process')
}
</script>

<style scoped>
.home {
  max-width: 1200px;
  margin: 0 auto;
}

.welcome-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.welcome-content {
  padding: 20px 0;
}

.intro {
  margin-bottom: 30px;
}

.intro h2 {
  text-align: center;
  margin-bottom: 30px;
  color: #333;
}

.feature-card {
  height: 100%;
  text-align: center;
  transition: transform 0.3s ease;
}

.feature-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1);
}

.feature-icon {
  font-size: 48px;
  margin-bottom: 15px;
}

.feature-card h3 {
  margin-bottom: 10px;
  color: #333;
}

.feature-card p {
  color: #666;
  line-height: 1.5;
}

.action {
  text-align: center;
  margin-top: 30px;
}

.usage-card {
  margin-top: 20px;
}

.usage-steps {
  margin-top: 20px;
}
</style>