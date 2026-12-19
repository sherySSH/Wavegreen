import { defineStore } from 'pinia'
import { api } from '../lib/api'
import type { Bucket, Task, TaskInput, TaskStatus, TimeLog, TimeLogInput } from '../types'

export const useBoardStore = defineStore('board', {
  state: () => ({
    buckets: [] as Bucket[],
    tasks: [] as Task[],
    loading: false,
  }),
  getters: {
    totalHours: (state) => state.tasks.reduce((total, task) => total + task.hours_spent, 0),
    activeCount: (state) => state.tasks.filter((task) => task.status === 'in_progress').length,
    blockedCount: (state) => state.tasks.filter((task) => task.status === 'blocked').length,
  },
  actions: {
    async loadBoard() {
      this.loading = true
      try {
        const [buckets, tasks] = await Promise.all([
          api<Bucket[]>('/buckets'),
          api<Task[]>('/tasks'),
        ])
        this.buckets = buckets
        this.tasks = tasks
      } finally {
        this.loading = false
      }
    },
    async createTask(input: TaskInput) {
      const task = await api<Task>('/tasks', {
        method: 'POST',
        body: JSON.stringify(input),
      })
      this.tasks.unshift(task)
    },
    async updateTask(id: string, input: Partial<TaskInput>) {
      const updated = await api<Task>(`/tasks/${id}`, {
        method: 'PATCH',
        body: JSON.stringify(input),
      })
      this.replaceTask(updated)
    },
    async moveTask(id: string, bucketId: string, status: TaskStatus) {
      const index = this.tasks.findIndex((task) => task.id === id)
      if (index < 0) return
      const original = { ...this.tasks[index] }
      this.tasks[index] = { ...original, bucket_id: bucketId, status }
      try {
        await this.updateTask(id, { bucket_id: bucketId, status })
      } catch (error) {
        this.tasks[index] = original
        throw error
      }
    },
    async addTime(id: string, hours: number) {
      await this.logTime(id, { hours })
    },
    async logTime(id: string, input: TimeLogInput) {
      const updated = await api<Task>(`/tasks/${id}/time-logs`, {
        method: 'POST',
        body: JSON.stringify(input),
      })
      this.replaceTask(updated)
      return updated
    },
    async fetchTimeLogs(id: string) {
      return api<TimeLog[]>(`/tasks/${id}/time-logs`)
    },
    async deleteTimeLog(taskId: string, logId: string) {
      const updated = await api<Task>(`/tasks/${taskId}/time-logs/${logId}`, { method: 'DELETE' })
      this.replaceTask(updated)
      return updated
    },
    async deleteTask(id: string) {
      await api<void>(`/tasks/${id}`, { method: 'DELETE' })
      this.tasks = this.tasks.filter((task) => task.id !== id)
    },
    replaceTask(updated: Task) {
      const index = this.tasks.findIndex((task) => task.id === updated.id)
      if (index >= 0) this.tasks[index] = updated
    },
  },
})
