import { createRouter, createWebHistory } from 'vue-router'
import BoardView from './views/BoardView.vue'
import LoginView from './views/LoginView.vue'

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/login', name: 'login', component: LoginView },
    { path: '/', name: 'board', component: BoardView, meta: { requiresAuth: true } },
  ],
})

router.beforeEach((to) => {
  const hasToken = Boolean(localStorage.getItem('task-tracker-token'))
  if (to.meta.requiresAuth && !hasToken) return { name: 'login' }
  if (to.name === 'login' && hasToken) return { name: 'board' }
})
