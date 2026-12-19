import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { localDateISO } from '../lib/dates'
import type { Task } from '../types'
import { useBoardStore } from './board'

const task: Task = {
  id: 't1',
  bucket_id: 'b1',
  user_id: 'u1',
  title: 'Investigate latency',
  description: null,
  status: 'in_progress',
  hours_spent: 2,
  created_at: '2026-12-01T00:00:00',
  updated_at: '2026-12-01T00:00:00',
}

function respond(body: unknown, status = 200) {
  return Promise.resolve(new Response(JSON.stringify(body), { status }))
}

describe('board store time logging', () => {
  const fetchMock = vi.fn()

  beforeEach(() => {
    setActivePinia(createPinia())
    vi.stubGlobal('fetch', fetchMock)
    vi.stubGlobal('localStorage', { getItem: () => 'token' })
    fetchMock.mockReset()
  })

  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('posts hours, date and note, then updates the task total', async () => {
    const board = useBoardStore()
    board.tasks = [{ ...task }]
    fetchMock.mockReturnValueOnce(respond({ ...task, hours_spent: 5 }))

    await board.logTime('t1', { hours: 3, work_date: '2026-12-18', note: 'Traced queries' })

    const [url, init] = fetchMock.mock.calls[0]
    expect(url).toMatch(/\/tasks\/t1\/time-logs$/)
    expect(init.method).toBe('POST')
    expect(JSON.parse(init.body)).toEqual({ hours: 3, work_date: '2026-12-18', note: 'Traced queries' })
    expect(board.tasks[0].hours_spent).toBe(5)
  })

  it('deletes an entry and applies the reversed total', async () => {
    const board = useBoardStore()
    board.tasks = [{ ...task }]
    fetchMock.mockReturnValueOnce(respond({ ...task, hours_spent: 0 }))

    await board.deleteTimeLog('t1', 'log1')

    const [url, init] = fetchMock.mock.calls[0]
    expect(url).toMatch(/\/tasks\/t1\/time-logs\/log1$/)
    expect(init.method).toBe('DELETE')
    expect(board.tasks[0].hours_spent).toBe(0)
  })

  it('surfaces the API error and leaves the total unchanged', async () => {
    const board = useBoardStore()
    board.tasks = [{ ...task }]
    fetchMock.mockReturnValueOnce(respond({ detail: 'Time Taken cannot be negative' }, 400))

    await expect(board.logTime('t1', { hours: -5 })).rejects.toThrow('Time Taken cannot be negative')
    expect(board.tasks[0].hours_spent).toBe(2)
  })
})

describe('localDateISO', () => {
  it('formats using local calendar fields', () => {
    expect(localDateISO(new Date(2026, 0, 5, 23, 30))).toBe('2026-01-05')
  })
})
