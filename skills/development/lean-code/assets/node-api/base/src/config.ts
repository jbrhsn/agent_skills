import { z } from 'zod'

/** The only place that reads process.env. Invalid config crashes at startup. */
export const env = z
  .object({
    NODE_ENV: z.enum(['development', 'test', 'production']).default('development'),
    PORT: z.coerce.number().int().positive().default(3000),
  })
  .parse(process.env)
