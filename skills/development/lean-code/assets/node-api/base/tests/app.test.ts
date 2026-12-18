import { describe, expect, it } from 'vitest'
import { createApp } from '../src/app.ts'
import { NoteService } from '../src/features/notes/service.ts'

const app = createApp({ notes: new NoteService() })

const postNote = (body: unknown) =>
  app.request('/notes', {
    method: 'POST',
    body: JSON.stringify(body),
    headers: { 'content-type': 'application/json' },
  })

describe('notes API', () => {
  it('reports health', async () => {
    const res = await app.request('/health')
    expect(await res.json()).toEqual({ status: 'ok' })
  })

  it('creates and fetches a note', async () => {
    const created = await postNote({ text: ' hello ' })
    expect(created.status).toBe(201)
    const { id } = (await created.json()) as { id: string }
    const fetched = await app.request(`/notes/${id}`)
    expect(await fetched.json()).toEqual({ id, text: 'hello' })
  })

  it('rejects an empty note', async () => {
    expect((await postNote({ text: '' })).status).toBe(400)
  })

  it('returns 404 for a missing note', async () => {
    expect((await app.request('/notes/missing')).status).toBe(404)
  })
})
