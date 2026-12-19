<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue'
import { ApiError } from '../lib/api'
import { localDateISO } from '../lib/dates'
import { useBoardStore } from '../stores/board'
import type { Task, TimeLog } from '../types'

const props = defineProps<{ task: Task }>()

const board = useBoardStore()
// The modal holds a snapshot; read the live task so the total updates after logging.
const current = computed(() => board.tasks.find((item) => item.id === props.task.id) ?? props.task)
const logs = ref<TimeLog[]>([])
const loading = ref(false)
const saving = ref(false)
const error = ref('')
const entry = reactive({ hours: 1, work_date: localDateISO(), note: '' })

async function loadLogs() {
  loading.value = true
  error.value = ''
  try {
    logs.value = await board.fetchTimeLogs(props.task.id)
  } catch (err) {
    error.value = describe(err)
  } finally {
    loading.value = false
  }
}

watch(() => props.task.id, loadLogs, { immediate: true })

const isValidHours = () => Number.isInteger(entry.hours) && entry.hours !== 0 && Math.abs(entry.hours) <= 24

async function submit() {
  if (!isValidHours() || saving.value) return
  saving.value = true
  error.value = ''
  try {
    await board.logTime(props.task.id, {
      hours: entry.hours,
      work_date: entry.work_date || undefined,
      note: entry.note.trim() || null,
    })
    entry.hours = 1
    entry.note = ''
    await loadLogs()
  } catch (err) {
    error.value = describe(err)
  } finally {
    saving.value = false
  }
}

async function remove(log: TimeLog) {
  if (!window.confirm(`Remove ${formatHours(log.hours)} logged on ${formatDate(log.work_date)}?`)) return
  error.value = ''
  try {
    await board.deleteTimeLog(props.task.id, log.id)
    logs.value = logs.value.filter((item) => item.id !== log.id)
  } catch (err) {
    error.value = describe(err)
  }
}

function describe(err: unknown) {
  return err instanceof ApiError ? err.message : 'Something went wrong. Try again.'
}

function formatHours(hours: number) {
  return `${hours > 0 ? '+' : '−'}${Math.abs(hours)}h`
}

function formatDate(isoDate: string) {
  const [year, month, day] = isoDate.split('-').map(Number)
  return new Date(year, month - 1, day).toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' })
}
</script>

<template>
  <section class="time-log" aria-labelledby="time-log-title">
    <header class="time-log__header">
      <h3 id="time-log-title">Time log</h3>
      <span class="time-pill">{{ current.hours_spent }}h total</span>
    </header>

    <div class="time-log__form" @keydown.enter.prevent="submit">
      <label>
        Hours <span class="label-hint">negative to correct</span>
        <input v-model.number="entry.hours" type="number" step="1" :aria-invalid="!isValidHours()" />
      </label>
      <label>
        Date worked
        <input v-model="entry.work_date" type="date" />
      </label>
      <label class="time-log__note">
        Note <span class="label-hint">optional</span>
        <input v-model="entry.note" maxlength="500" placeholder="What did you work on?" />
      </label>
      <button type="button" class="button secondary compact" :disabled="saving || !isValidHours()" @click="submit">
        {{ saving ? 'Logging…' : 'Log time' }}
      </button>
    </div>

    <p v-if="error" class="time-log__error" role="alert">{{ error }}</p>
    <p v-if="loading" class="time-log__empty">Loading entries…</p>
    <p v-else-if="!logs.length" class="time-log__empty">No time logged yet.</p>
    <ul v-else class="time-log__list">
      <li v-for="log in logs" :key="log.id">
        <span class="time-log__hours" :class="{ negative: log.hours < 0 }">{{ formatHours(log.hours) }}</span>
        <span class="time-log__date">{{ formatDate(log.work_date) }}</span>
        <span class="time-log__text">{{ log.note }}</span>
        <button type="button" class="text-button danger" :aria-label="`Remove ${formatHours(log.hours)} entry`" @click="remove(log)">
          Remove
        </button>
      </li>
    </ul>
  </section>
</template>
