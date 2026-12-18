import assert from 'node:assert/strict'
import { existsSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { afterEach, beforeEach, describe, it } from 'node:test'
import memory from './index.ts'

const originalHome = process.env.XDG_DATA_HOME
const preference = 'Prefer short replies.'
let directory: string
let file: string

beforeEach(() => {
  directory = mkdtempSync(join(tmpdir(), 'opencode-memory-'))
  process.env.XDG_DATA_HOME = directory
  file = join(directory, 'opencode', 'memory.json')
})

afterEach(() => {
  if (originalHome === undefined) delete process.env.XDG_DATA_HOME
  else process.env.XDG_DATA_HOME = originalHome

  rmSync(directory, { recursive: true, force: true })
})

async function newSession() {
  const hooks = await memory()
  const system: string[] = []
  await hooks['experimental.chat.system.transform']({}, { system })

  return system.join('\n')
}

async function manage(action: string, text?: string, id?: string) {
  const hooks = await memory()

  return hooks.tool.local_memory.execute({ action, text, id })
}

describe('local memory', () => {
  describe('when no memory action is requested', () => {
    it('loads context without capturing messages or creating storage', async () => {
      await newSession()
      assert.equal('chat.message' in await memory(), false)
      assert.equal(existsSync(file), false)
    })
  })

  describe('when the agent saves a requested preference', () => {
    let id: string

    beforeEach(async () => {
      await manage('save', preference)
      id = Object.keys(JSON.parse(readFileSync(file, 'utf8')))[0]
    })

    it('recalls the note in a fresh session', async () => {
      assert.ok((await newSession()).includes(preference))
    })

    it('keeps storage private', () => {
      assert.equal(statSync(file).mode & 0o777, 0o600)
    })

    it('replaces the selected note without changing its ID', async () => {
      await manage('update', 'Prefer tables.', id)
      assert.deepEqual(JSON.parse(await manage('list')), { [id]: 'Prefer tables.' })
    })

    it('removes only the selected note', async () => {
      await manage('save', 'Prefer tables.')
      await manage('forget', undefined, id)
      assert.deepEqual(Object.values(JSON.parse(await manage('list'))), ['Prefer tables.'])
    })

    it('deduplicates notes', async () => {
      await manage('save', preference)
      assert.deepEqual(JSON.parse(await manage('list')), { [id]: preference })
    })

    it('rejects ambiguous changes', async () => {
      await manage('update', 'New preference')
      await manage('forget')
      await manage('save', '  ')
      assert.deepEqual(JSON.parse(await manage('list')), { [id]: preference })
    })

    it('preserves unreadable storage', async () => {
      writeFileSync(file, 'broken')
      await assert.rejects(manage('save', 'New preference'))
      assert.equal(readFileSync(file, 'utf8'), 'broken')
    })
  })
})
