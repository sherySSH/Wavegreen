<script setup lang="ts">
import { reactive, watch } from 'vue'
import TimeLogPanel from './TimeLogPanel.vue'
import type { Bucket, Task, TaskInput, TaskStatus } from '../types'
import { statuses } from '../types'

const props = defineProps<{
  open: boolean
  buckets: Bucket[]
  task?: Task | null
  defaultBucketId?: string
  defaultStatus?: TaskStatus
  saving?: boolean
}>()

const emit = defineEmits<{
  close: []
  save: [input: TaskInput]
}>()

const form = reactive<TaskInput>({
  bucket_id: '',
  title: '',
  description: null,
  status: 'backlog',
  hours_spent: 0,
})

watch(
  () => [props.open, props.task, props.defaultBucketId, props.defaultStatus] as const,
  () => {
    if (!props.open) return
    form.bucket_id = props.task?.bucket_id ?? props.defaultBucketId ?? props.buckets[0]?.id ?? ''
    form.title = props.task?.title ?? ''
    form.description = props.task?.description ?? null
    form.status = props.task?.status ?? props.defaultStatus ?? 'backlog'
    form.hours_spent = props.task?.hours_spent ?? 0
  },
  { immediate: true },
)

function submit() {
  if (!form.title.trim() || !form.bucket_id) return
  emit('save', {
    ...form,
    title: form.title.trim(),
    description: form.description?.trim() || null,
  })
}
</script>

<template>
  <div v-if="open" class="modal-backdrop" @mousedown.self="emit('close')">
    <form class="modal" aria-modal="true" role="dialog" aria-labelledby="task-modal-title" @submit.prevent="submit">
      <div class="modal__header">
        <div>
          <span class="eyebrow">{{ task ? 'Refine the work' : 'Capture the work' }}</span>
          <h2 id="task-modal-title">{{ task ? 'Edit task' : 'New task' }}</h2>
        </div>
        <button type="button" class="icon-button" aria-label="Close" @click="emit('close')">×</button>
      </div>

      <label>
        Title
        <input v-model="form.title" required maxlength="200" autofocus placeholder="What needs your attention?" />
      </label>
      <label>
        Notes <span class="label-hint">optional</span>
        <textarea v-model="form.description" maxlength="2000" rows="4" placeholder="Context, links, or the next concrete step"></textarea>
      </label>
      <div class="form-row">
        <label>
          Work type
          <select v-model="form.bucket_id" required>
            <option v-for="bucket in buckets" :key="bucket.id" :value="bucket.id">{{ bucket.name }}</option>
          </select>
        </label>
        <label>
          Status
          <select v-model="form.status">
            <option v-for="status in statuses" :key="status.value" :value="status.value">{{ status.label }}</option>
          </select>
        </label>
      </div>
      <label v-if="!task">
        Time Taken <span class="label-hint">integer hours</span>
        <input v-model.number="form.hours_spent" type="number" min="0" step="1" />
      </label>

      <TimeLogPanel v-if="task" :task="task" />

      <div class="modal__footer">
        <button type="button" class="button secondary" @click="emit('close')">Cancel</button>
        <button type="submit" class="button primary" :disabled="saving || !form.title.trim()">
          {{ saving ? 'Saving…' : task ? 'Save changes' : 'Add to board' }}
        </button>
      </div>
    </form>
  </div>
</template>
