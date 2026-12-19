export type TaskStatus = 'backlog' | 'in_progress' | 'blocked' | 'done'

export interface User {
  id: string
  username: string
}

export interface Bucket {
  id: string
  name: string
  display_order: number
}

export interface Task {
  id: string
  bucket_id: string
  user_id: string
  title: string
  description: string | null
  status: TaskStatus
  hours_spent: number
  created_at: string
  updated_at: string
}

export interface TaskInput {
  bucket_id: string
  title: string
  description: string | null
  status: TaskStatus
  hours_spent: number
}

export interface TimeLog {
  id: string
  task_id: string
  user_id: string
  hours: number
  work_date: string
  note: string | null
  logged_at: string
}

export interface TimeLogInput {
  hours: number
  work_date?: string
  note?: string | null
}

export const statuses: Array<{ value: TaskStatus; label: string }> = [
  { value: 'backlog', label: 'Backlog' },
  { value: 'in_progress', label: 'In progress' },
  { value: 'blocked', label: 'Blocked' },
  { value: 'done', label: 'Done' },
]
