import { zValidator } from '@hono/zod-validator'
import { Hono } from 'hono'
import { NewNote } from './schema.ts'
import type { NoteService } from './service.ts'

export const noteRoutes = (notes: NoteService) =>
  new Hono()
    .get('/', (c) => c.json(notes.list()))
    .get('/:id', (c) => c.json(notes.get(c.req.param('id'))))
    .post('/', zValidator('json', NewNote), (c) => c.json(notes.add(c.req.valid('json')), 201))
