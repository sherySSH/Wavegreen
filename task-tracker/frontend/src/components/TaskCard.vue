<script setup lang="ts">
import type { Task, TaskStatus } from '../types'
import { statuses } from '../types'

const props = defineProps<{ task: Task; busy?: boolean }>()
const emit = defineEmits<{
  edit: [task: Task]
  logTime: [task: Task]
  delete: [task: Task]
  time: [task: Task, amount: number]
  status: [task: Task, status: TaskStatus]
}>()

function startDrag(event: DragEvent) {
  event.dataTransfer?.setData('text/task-id', props.task.id)
  if (event.dataTransfer) event.dataTransfer.effectAllowed = 'move'
}
</script>

<template>
  <article
    class="task-card"
    :class="{ 'is-busy': busy }"
    draggable="true"
    tabindex="0"
    :aria-label="`${task.title}, ${task.hours_spent} hours`"
    @dragstart="startDrag"
  >
    <div class="task-card__topline">
      <span class="drag-handle" aria-hidden="true">⠿</span>
      <span class="time-pill">{{ task.hours_spent }}h</span>
    </div>
    <h4>{{ task.title }}</h4>
    <p v-if="task.description">{{ task.description }}</p>
    <div class="task-card__controls">
      <label class="sr-only" :for="`status-${task.id}`">Task status</label>
      <select
        :id="`status-${task.id}`"
        class="status-select"
        :value="task.status"
        :disabled="busy"
        @change="emit('status', task, ($event.target as HTMLSelectElement).value as TaskStatus)"
      >
        <option v-for="status in statuses" :key="status.value" :value="status.value">
          {{ status.label }}
        </option>
      </select>
      <div class="time-stepper" aria-label="Adjust Time Taken">
        <button
          type="button"
          title="Subtract one hour"
          :disabled="busy || task.hours_spent === 0"
          @click="emit('time', task, -1)"
        >−</button>
        <button type="button" title="Add one hour" :disabled="busy" @click="emit('time', task, 1)">
          +
        </button>
      </div>
    </div>
    <div class="task-card__actions">
      <button type="button" class="text-button" @click="emit('edit', task)">Edit</button>
      <button type="button" class="text-button" @click="emit('logTime', task)">Log time</button>
      <button type="button" class="text-button danger" @click="emit('delete', task)">Delete</button>
    </div>
  </article>
</template>
