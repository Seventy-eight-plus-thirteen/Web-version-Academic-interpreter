import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'Home',
    component: () => import('../views/HomeView.vue')
  },
  {
    path: '/process',
    name: 'Process',
    component: () => import('../views/ProcessView.vue')
  },
  {
    path: '/result',
    name: 'Result',
    component: () => import('../views/ResultView.vue')
  },
  {
    path: '/download',
    name: 'Download',
    component: () => import('../views/DownloadView.vue')
  },
  {
    path: '/rag',
    name: 'RAG',
    component: () => import('../views/RAGView.vue')
  }
]

const router = createRouter({
  history: createWebHistory('/static/'),
  routes
})

export default router