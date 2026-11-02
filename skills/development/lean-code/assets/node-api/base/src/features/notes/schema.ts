import { z } from 'zod'

export const NewNote = z.object({ text: z.string().trim().min(1).max(1000) })
export type NewNote = z.infer<typeof NewNote>
export type Note = NewNote & { id: string }
