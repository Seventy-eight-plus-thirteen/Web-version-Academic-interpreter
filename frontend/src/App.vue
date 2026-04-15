<template>
  <div class="app">
    <el-container>
      <el-header height="60px" class="header">
        <div class="logo">学术论文智能解析与演示系统</div>
        <div class="header-right">
          <el-button 
            type="primary" 
            @click="showConfig = true"
            class="config-btn-main"
          >
            <el-icon><Setting /></el-icon>
            API配置
          </el-button>
        </div>
      </el-header>
      <el-main class="main">
        <router-view />
      </el-main>
      <el-footer height="40px" class="footer">
        <div class="footer-content">© 2026 学术论文智能解析与演示系统</div>
      </el-footer>
    </el-container>
    
    <!-- 配置面板 -->
    <ConfigPanel v-model="showConfig" />
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { Setting } from '@element-plus/icons-vue'
import ConfigPanel from './components/ConfigPanel.vue'

const showConfig = ref(false)
</script>

<style scoped>
.app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  background-color: #4CAF50;
  color: white;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
}

.logo {
  font-size: 20px;
  font-weight: bold;
}

.menu {
  background-color: transparent;
  border-bottom: none;
}

.menu .el-menu-item {
  color: white;
}

.menu .el-menu-item.is-active {
  background-color: rgba(255, 255, 255, 0.2);
  color: white;
}

.main {
  flex: 1;
  padding: 20px;
  background-color: #f5f5f5;
}

.footer {
  background-color: #333;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
}

.header-right {
  display: flex;
  align-items: center;
}

.config-btn-main {
  margin-left: 20px;
  font-size: 14px;
  padding: 8px 16px;
  border-radius: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>