<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import TaskCard from '../components/TaskCard.vue'
import TaskModal from '../components/TaskModal.vue'
import { ApiError } from '../lib/api'
import { useAuthStore } from '../stores/auth'
import { useBoardStore } from '../stores/board'
import type { Task, TaskInput, TaskStatus } from '../types'
import { statuses } from '../types'

const auth = useAuthStore()
const board = useBoardStore()
const router = useRouter()
const modalOpen = ref(false)
const editingTask = ref<Task | null>(null)
const defaultBucketId = ref('')
const defaultStatus = ref<TaskStatus>('backlog')
const saving = ref(false)
const busyTaskId = ref('')
const message = ref('')

const doneCount = computed(() => board.tasks.filter((task) => task.status === 'done').length)

onMounted(async () => {
  const valid = await auth.loadUser()
  if (!valid) return router.push('/login')
  try {
    await board.loadBoard()
  } catch (error) {
    showError(error)
  }
})

function tasksFor(bucketId: string, status: TaskStatus) {
  return board.tasks.filter((task) => task.bucket_id === bucketId && task.status === status)
}

function bucketHours(bucketId: string) {
  return board.tasks
    .filter((task) => task.bucket_id === bucketId)
    .reduce((total, task) => total + task.hours_spent, 0)
}

function openCreate(bucketId = board.buckets[0]?.id ?? '', status: TaskStatus = 'backlog') {
  editingTask.value = null
  defaultBucketId.value = bucketId
  defaultStatus.value = status
  modalOpen.value = true
}

function openEdit(task: Task) {
  editingTask.value = task
  modalOpen.value = true
}

async function saveTask(input: TaskInput) {
  saving.value = true
  try {
    if (editingTask.value) {
      const { hours_spent: _hours, ...update } = input
      await board.updateTask(editingTask.value.id, update)
    } else {
      await board.createTask(input)
    }
    modalOpen.value = false
  } catch (error) {
    showError(error)
  } finally {
    saving.value = false
  }
}

async function moveTask(task: Task, bucketId: string, status: TaskStatus) {
  if (task.bucket_id === bucketId && task.status === status) return
  busyTaskId.value = task.id
  try {
    await board.moveTask(task.id, bucketId, status)
  } catch (error) {
    showError(error)
  } finally {
    busyTaskId.value = ''
  }
}

async function dropTask(event: DragEvent, bucketId: string, status: TaskStatus) {
  const id = event.dataTransfer?.getData('text/task-id')
  const task = board.tasks.find((item) => item.id === id)
  if (task) await moveTask(task, bucketId, status)
}

async function adjustTime(task: Task, amount: number) {
  busyTaskId.value = task.id
  try {
    await board.addTime(task.id, amount)
  } catch (error) {
    showError(error)
  } finally {
    busyTaskId.value = ''
  }
}

async function removeTask(task: Task) {
  if (!window.confirm(`Delete “${task.title}”?`)) return
  try {
    await board.deleteTask(task.id)
  } catch (error) {
    showError(error)
  }
}

function showError(error: unknown) {
  message.value = error instanceof ApiError ? error.message : 'Something went wrong. Try again.'
  window.setTimeout(() => (message.value = ''), 5000)
}

function logout() {
  auth.logout()
  router.push('/login')
}
</script>

<template>
  <main class="board-page">
    <header class="topbar">
      <div class="brand-lockup"><span class="brand-mark small">WS</span><strong>Working Set</strong></div>
      <div class="topbar__actions">
        <span class="user-chip">{{ auth.user?.username }}</span>
        <button class="text-button" type="button" @click="logout">Sign out</button>
      </div>
    </header>

    <section class="board-intro">
      <div>
        <p class="eyebrow">Today’s working set</p>
        <h1>Make the next move obvious.</h1>
        <p>Track the work in motion, surface what is blocked, and keep a truthful record of your time.</p>
      </div>
      <button class="button primary" type="button" :disabled="!board.buckets.length" @click="openCreate()">+ New task</button>
    </section>

    <section class="metrics" aria-label="Workload summary">
      <div><span>Total tracked</span><strong>{{ board.totalHours }}<small>h</small></strong></div>
      <div><span>In progress</span><strong>{{ board.activeCount }}</strong></div>
      <div><span>Blocked</span><strong class="metric-alert">{{ board.blockedCount }}</strong></div>
      <div><span>Done</span><strong>{{ doneCount }}</strong></div>
    </section>

    <div v-if="message" class="toast" role="alert">{{ message }}</div>
    <div v-if="board.loading" class="loading-state">Loading your working set…</div>

    <section v-else class="work-buckets">
      <article v-for="(bucket, bucketIndex) in board.buckets" :key="bucket.id" class="work-bucket">
        <header class="work-bucket__header">
          <div class="bucket-index">0{{ bucketIndex + 1 }}</div>
          <div><h2>{{ bucket.name }}</h2><span>{{ bucketHours(bucket.id) }} hours tracked</span></div>
          <button class="button secondary compact" type="button" @click="openCreate(bucket.id)">Add task</button>
        </header>

        <div class="status-grid">
          <section
            v-for="status in statuses"
            :key="status.value"
            class="status-lane"
            :class="`status-lane--${status.value}`"
            @dragover.prevent
            @drop="dropTask($event, bucket.id, status.value)"
          >
            <header>
              <span>{{ status.label }}</span>
              <b>{{ tasksFor(bucket.id, status.value).length }}</b>
            </header>
            <div class="task-list">
              <TaskCard
                v-for="task in tasksFor(bucket.id, status.value)"
                :key="task.id"
                :task="task"
                :busy="busyTaskId === task.id"
                @edit="openEdit"
                @log-time="openEdit"
                @delete="removeTask"
                @time="adjustTime"
                @status="(item, nextStatus) => moveTask(item, item.bucket_id, nextStatus)"
              />
              <button class="lane-add" type="button" @click="openCreate(bucket.id, status.value)">+ Add here</button>
            </div>
          </section>
        </div>
      </article>
    </section>

    <TaskModal
      :open="modalOpen"
      :buckets="board.buckets"
      :task="editingTask"
      :default-bucket-id="defaultBucketId"
      :default-status="defaultStatus"
      :saving="saving"
      @close="modalOpen = false"
      @save="saveTask"
    />
  </main>
</template>
