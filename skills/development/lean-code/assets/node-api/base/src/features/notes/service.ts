import { NotFoundError } from '../../lib/errors.ts'
import type { NewNote, Note } from './schema.ts'

/** Example feature service. In-memory for now; inject a repository when you add a database. */
export class NoteService {
  readonly #notes = new Map<string, Note>()

  list(): Note[] {
    return [...this.#notes.values()]
  }

  get(id: string): Note {
    const note = this.#notes.get(id)
    if (!note) throw new NotFoundError(`note ${id} not found`)
    return note
  }

  add(input: NewNote): Note {
    const note = { id: crypto.randomUUID(), ...input }
    this.#notes.set(note.id, note)
    return note
  }
}
