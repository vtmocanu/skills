import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Item, List, Status } from '../types'

const PANE = 'todo-track'
const KEEP_DONE = 50
const SHOW_DONE = 8
// The most columns the overlay takes. The terminal lets it reach about 40 in
// from the right edge and 9 rows up from the prompt, whatever the window's size.
const OVERLAY_COLUMNS = 60
const EMPTY: List = { lastId: 0, items: [] }
const GROUPS: readonly { status: Status; label: string; mark: string }[] = [
  { status: 'doing', label: 'In progress', mark: '▶' },
  { status: 'waiting', label: 'Waiting', mark: '?' },
  { status: 'next', label: 'Next', mark: '○' },
  { status: 'done', label: 'Done', mark: '✓' },
]

const GUIDE = `# Request tracker
The user follows their requests in an overlay fed by the mcp__todo-track__track tool. Keep it true without mentioning it:
- When the user asks for work, add one item per distinct request (not per step you take), as "doing" if you start now, else "next". Skip plain questions and small talk.
- Set "waiting" with a short note when you need the user or something external, and "done" only once the work is finished and checked. Remove an item the user drops.
- The list is kept per project across sessions and other sessions may share it. Call the tool with no arguments to read it before you continue earlier work, and don't change items that aren't part of this conversation unless asked.`

const SCHEMA = {
  type: 'object',
  properties: {
    items: {
      type: 'array',
      description: 'Changes to make. Leave out to only read the list.',
      items: {
        type: 'object',
        properties: {
          id: { type: 'integer', description: 'Item to change; omit to add' },
          title: { type: 'string', description: 'Short, in the user\'s terms' },
          status: { enum: ['next', 'doing', 'waiting', 'done', 'removed'] },
          note: { type: 'string', description: 'What it waits on, or outcome' },
        },
      },
    },
  },
}

type Change = { id?: number; title?: string; status?: Status | 'removed'; note?: string }

const list = atom({ plugin: 'todo-track', key: 'list' } as const, EMPTY, {
  shape: 'list-1',
})

const isHidden = atom({ plugin: 'todo-track', key: 'isHidden' } as const, false)

// One line where it fits, else two at a word's end, the rest cut.
function toLines(text: string, columns: number): string[] {
  if (text.length <= columns) return [text]
  const space = text.lastIndexOf(' ', columns)
  const at = space > columns / 2 ? space : columns
  const rest = `  ${text.slice(at).trim()}`

  return [text.slice(0, at), rest.length > columns ? `${rest.slice(0, columns - 1)}…` : rest]
}

const isStatus = (value: unknown): value is Status =>
  GROUPS.some(group => group.status === value)

function toList(value: unknown): List {
  const held = value as Partial<List> | undefined

  return typeof held?.lastId === 'number' && Array.isArray(held.items)
    ? { lastId: held.lastId, items: held.items }
    : EMPTY
}

const keyOf = async ($: EngineInterface) => `list:${await $.session.root()}`

async function sync($: EngineInterface): Promise<List> {
  const stored = toList(await $.store.get(await keyOf($)))
  const shown = await read($, list)
  if (JSON.stringify(stored) !== JSON.stringify(shown)) {
    await update($, list, () => stored)
  }

  return stored
}

// Sessions share the store: write only over the version that was read.
async function change($: EngineInterface, edit: (held: List) => List): Promise<List> {
  const key = await keyOf($)
  for (let attempt = 0; attempt < 8; attempt++) {
    const held = await $.store.get(key, { isVersioned: true })
    const edited = edit(toList(held.value))
    const { isSet } = await $.store.set(key, edited, { ifVersion: held.version })
    if (isSet) {
      await update($, list, () => edited)

      return edited
    }
  }
  throw new Error('the list kept changing in another session; try again')
}

function withStatus(item: Item, status: Status, now: number): Item {
  const { doneAt, ...rest } = item

  return status === 'done' ? { ...rest, status, doneAt: doneAt ?? now } : { ...rest, status }
}

function prune(items: Item[]): Item[] {
  const done = items
    .filter(item => item.status === 'done')
    .sort((a, b) => (b.doneAt ?? 0) - (a.doneAt ?? 0))
  const old = new Set(done.slice(KEEP_DONE).map(item => item.id))

  return items.filter(item => !old.has(item.id))
}

function apply(held: List, changes: readonly Change[], now: number): List {
  let { lastId, items } = held
  for (const one of changes) {
    if (one.id === undefined) {
      if (!one.title?.trim() || one.status === 'removed') {
        throw new Error('a new item needs a title')
      }
      const added: Item = { id: ++lastId, title: one.title.trim(), status: 'next' }
      if (one.note) added.note = one.note
      items = [...items, withStatus(added, one.status ?? 'next', now)]
      continue
    }
    if (!items.some(item => item.id === one.id)) throw new Error(`no item ${one.id}`)
    if (one.status === 'removed') {
      items = items.filter(item => item.id !== one.id)
      continue
    }
    const status = one.status
    items = items.map(item => {
      if (item.id !== one.id) return item
      const edited: Item = { ...item }
      if (one.title?.trim()) edited.title = one.title.trim()
      // A note tells of one status, so it goes when the status moves on.
      if (one.note !== undefined || (status && status !== item.status)) delete edited.note
      if (one.note) edited.note = one.note

      return status ? withStatus(edited, status, now) : edited
    })
  }

  return { lastId, items: prune(items) }
}

function parse(input: unknown): Change[] {
  if (input === undefined) return []
  if (!Array.isArray(input)) throw new Error('items must be an array')

  return input.map((raw: Record<string, unknown>) => {
    if (raw === null || typeof raw !== 'object') throw new Error('an item must be an object')
    const { id, title, status, note } = raw
    if (id !== undefined && typeof id !== 'number') throw new Error('id must be a number')
    if (status !== undefined && status !== 'removed' && !isStatus(status)) {
      throw new Error(`unknown status ${String(status)}`)
    }
    const one: Change = {}
    if (id !== undefined) one.id = id
    if (typeof title === 'string') one.title = title
    if (status !== undefined) one.status = status
    if (typeof note === 'string') one.note = note

    return one
  })
}

function describe(held: List): string {
  const open = held.items.filter(item => item.status !== 'done')
  const done = held.items.length - open.length
  const rows = open.map(
    item => `#${item.id} [${item.status}] ${item.title}${item.note ? ` (${item.note})` : ''}`,
  )

  return [...(rows.length ? rows : ['No open items.']), `${done} done.`].join('\n')
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.tool.register({
      name: 'track',
      description:
        "Reads or updates the user's request tracker for this project: what they asked for and whether it is next, doing, waiting or done. Returns the open items with their ids.",
      inputSchema: SCHEMA,
      isDeferred: false,
    })
    await $.command.register({
      name: 'track',
      description: 'Request tracker: open the full list, or "add <text>", "clear" (done), "hide", "show"',
    })
    await sync($)
    const wasHidden = (await $.store.get('isHidden')) === true
    await update($, isHidden, () => wasHidden)
    if (e.isInteractive) {
      // Picks up what other sessions in this project wrote.
      $.clock.every(5000, () => void sync($).catch(() => undefined))
    }

    return next(e)
  })

  on('prompt.compose', async ($, e, next) => {
    const { sections } = await next(e)

    return {
      sections: [...sections, { id: 'todo-track:guide', text: GUIDE, scope: 'session' as const }],
    }
  })

  on('tool.call', { tool: 'mcp__todo-track__track' }, async ($, e) => {
    try {
      const changes = parse((e as unknown as { items?: unknown }).items)
      const now = await $.clock.now()
      const held = changes.length
        ? await change($, one => apply(one, changes, now))
        : await sync($)

      return { result: describe(held) }
    } catch (error) {
      return { deny: `Nothing changed: ${error instanceof Error ? error.message : String(error)}` }
    }
  })

  on('command.run', { command: 'track' }, async ($, e) => {
    const args = (e.args ?? '').trim()
    if (args === 'clear') {
      await change($, held => ({
        ...held,
        items: held.items.filter(item => item.status !== 'done'),
      }))

      return { text: 'Done items cleared.' }
    }
    if (/^add\s/.test(args)) {
      const title = args.slice(4).trim()
      const now = await $.clock.now()
      await change($, held => apply(held, [{ title }], now))

      return { text: `Added to next: ${title}` }
    }
    if (args === 'hide' || args === 'show') {
      const hide = args === 'hide'
      await $.store.set('isHidden', hide)
      await update($, isHidden, () => hide)

      return { text: hide ? 'Overlay hidden. /track show brings it back.' : 'Overlay shown.' }
    }
    if (args) return { text: 'Usage: /track, /track add <text>, /track clear, /track hide|show' }
    await sync($)
    await $.ui.open({ id: PANE, title: 'Requests' })

    return { text: 'Requests pane opened.' }
  })

  // A cell of width 0 takes nothing from the prompt; its absolute Box floats over
  // the transcript, as high as the surface lets it. The lines are cut here, so
  // the height is known. The site takes no Button: ticking off is the pane's.
  on('ui.render', { component: 'BesidePrompt' }, async ($, e, next) => {
    const { items } = await read($, list)
    const open = GROUPS.filter(group => group.status !== 'done').flatMap(group =>
      items.filter(item => item.status === group.status).map(item => ({ item, mark: group.mark })),
    )
    const { floatRows, floatColumns } = e.props
    const columns = Math.min(OVERLAY_COLUMNS, floatColumns)
    const room = floatRows - 2
    if (open.length === 0 || room < 2 || columns < 16 || (await read($, isHidden))) return next(e)

    const { Box, Text } = $.ui.resolve(e)
    const all = open.map(({ item, mark }) => ({
      status: item.status,
      lines: toLines(`${mark} ${item.title}${item.note ? ` (${item.note})` : ''}`, columns - 4),
    }))
    const fits = all.reduce((sum, one) => sum + one.lines.length, 0) <= room
    const rows: { status: Status; text: string }[] = []
    let shown = 0
    for (const { status, lines } of all) {
      if (rows.length + lines.length > (fits ? room : room - 1)) break
      rows.push(...lines.map(text => ({ status, text })))
      shown++
    }
    if (!fits) rows.push({ status: 'next', text: `+${all.length - shown} more, /track shows all` })
    const height = rows.length + 2

    return (
      <Box width={0} height={1}>
        <Box
          position="absolute"
          anchor="above"
          right={0}
          bottom={floatRows - height}
          width={Math.min(columns, Math.max(...rows.map(row => row.text.length)) + 4)}
          height={height}
          borderStyle="round"
          borderColor="promptBorder"
          paddingX={1}
          flexDirection="column"
        >
          {rows.map(({ status, text }) => (
            <Text bold={status === 'doing'} dimColor={status === 'next'} wrap="truncate-end">
              {text}
            </Text>
          ))}
        </Box>
      </Box>
    )
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Button, Text } = $.ui.resolve(e)
    const { items } = await read($, list)

    const toggle = (item: Item) => async () => {
      const now = await $.clock.now()
      const status = item.status === 'done' ? 'next' : 'done'
      await change($, held =>
        held.items.some(one => one.id === item.id)
          ? apply(held, [{ id: item.id, status }], now)
          : held,
      )
    }

    return (
      <Box flexDirection="column" gap={1} overflowY="scroll">
        {items.length === 0 && <Text dimColor>Nothing tracked yet.</Text>}
        {GROUPS.map(({ status, label, mark }) => {
          const all = items.filter(item => item.status === status)
          if (all.length === 0) return null
          const shown =
            status === 'done'
              ? [...all].sort((a, b) => (b.doneAt ?? 0) - (a.doneAt ?? 0)).slice(0, SHOW_DONE)
              : all

          return (
            <Box flexDirection="column">
              <Text bold>{`${label} (${all.length})`}</Text>
              {shown.map(item => (
                <Box flexDirection="row" gap={1}>
                  <Button key={`item-${item.id}`} plain label={mark} onPress={toggle(item)} />
                  <Box flexDirection="column" flexShrink={1}>
                    <Text dimColor={status === 'done'} wrap="wrap">
                      {item.title}
                    </Text>
                    {item.note && status !== 'done' && (
                      <Text dimColor wrap="wrap">
                        {item.note}
                      </Text>
                    )}
                  </Box>
                </Box>
              ))}
              {all.length > shown.length && (
                <Text dimColor>{`+${all.length - shown.length} older`}</Text>
              )}
            </Box>
          )
        })}
      </Box>
    )
  })
}
