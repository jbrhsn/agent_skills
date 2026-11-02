import { Hono } from 'hono'
import { HTTPException } from 'hono/http-exception'
import { logger } from 'hono/logger'
import { secureHeaders } from 'hono/secure-headers'
import { noteRoutes } from './features/notes/routes.ts'
import type { NoteService } from './features/notes/service.ts'
import { NotFoundError } from './lib/errors.ts'

export type Deps = { notes: NoteService }

/** Builds the HTTP app from its dependencies. Tests pass fakes; index.ts passes real ones. */
export const createApp = ({ notes }: Deps) =>
  new Hono()
    .use(logger(), secureHeaders())
    .get('/health', (c) => c.json({ status: 'ok' }))
    .route('/notes', noteRoutes(notes))
    .onError((err, c) => {
      if (err instanceof HTTPException) return err.getResponse()
      if (err instanceof NotFoundError) return c.json({ error: err.message }, 404)
      console.error(err)
      return c.json({ error: 'Internal Server Error' }, 500)
    })

export type AppType = ReturnType<typeof createApp>
