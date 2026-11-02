import { serve } from '@hono/node-server'
import { createApp } from './app.ts'
import { env } from './config.ts'
import { NoteService } from './features/notes/service.ts'

const app = createApp({ notes: new NoteService() })

const server = serve({ fetch: app.fetch, port: env.PORT }, ({ port }) => {
  console.info(`listening on http://localhost:${port}`)
})

const shutdown = () => server.close(() => process.exit(0))
process.on('SIGINT', shutdown)
process.on('SIGTERM', shutdown)
