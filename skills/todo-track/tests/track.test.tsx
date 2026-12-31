import { expect, mock, test } from 'claude-code/testing'

const PANE = {
  plugin: 'todo-track',
  component: 'Pane',
  requestId: 'todo-track',
  props: {
    title: 'Requests',
    isFocused: false,
    bodyColumns: 40,
    placement: 'dock',
    scroll: { offset: 0, bodyRows: 20 },
    view: {},
  },
} as const
const TOOL = 'mcp__todo-track__track'

test('requests are added, moved, shown and ticked on every surface', async ($, on) => {
  mock.store(on)
  mock.clock(on)
  on('session.root', () => ({ value: '/repo' }))

  await $.tool.call({ tool: TOOL, items: [{ title: 'Fix DNS', status: 'doing' }, { title: 'Bump chart' }] } as never)
  const ran = await $.tool.call({ tool: TOOL, items: [{ id: 1, status: 'waiting', note: 'needs OK' }] } as never)
  expect(ran.result).toBe('#1 [waiting] Fix DNS (needs OK)\n#2 [next] Bump chart\n0 done.')

  for (const surface of ['terminal', 'desktop', 'vscode', 'mobile'] as const) {
    const ui = await $.ui.mount({ ...PANE, surface })
    expect(await ui.find({ type: 'Text', text: /Waiting \(1\)/ })).toBeDefined()
    expect(await ui.find({ type: 'Text', text: /needs OK/ })).toBeDefined()
    await ui.press({ key: 'item-2' })
    expect(await ui.find({ type: 'Text', text: /Done \(1\)/ })).toBeDefined()
    await ui.press({ key: 'item-2' })
    expect(await ui.find({ type: 'Text', text: /Next \(1\)/ })).toBeDefined()
    await ui.unmount()
  }
})

test('a bad change is refused whole', async ($, on) => {
  mock.store(on)
  mock.clock(on)
  on('session.root', () => ({ value: '/repo' }))

  const bad = await $.tool.call({ tool: TOOL, items: [{ title: 'A' }, { id: 9, status: 'done' }] } as never)
  expect(bad.deny).toBe('Nothing changed: no item 9')
  const after = await $.tool.call({ tool: TOOL } as never)
  expect(after.result).toBe('No open items.\n0 done.')
})

test('the list is per project and survives sessions', async ($, on) => {
  let root = '/a'
  mock.store(on, { 'list:/a': { lastId: 3, items: [{ id: 3, title: 'Old ask', status: 'next' }] } })
  mock.clock(on)
  on('session.root', () => ({ value: root }))

  expect((await $.tool.call({ tool: TOOL } as never)).result).toBe('#3 [next] Old ask\n0 done.')
  root = '/b'
  expect((await $.tool.call({ tool: TOOL } as never)).result).toBe('No open items.\n0 done.')
})

test('start registers the tool and command, and the guide joins the prompt', async ($, on) => {
  const seen: string[] = []
  mock.store(on)
  mock.clock(on)
  on('session.root', () => ({ value: '/repo' }))
  on('tool.register', (_, e) => { seen.push(`tool ${e.name}`); return { value: { tool: TOOL } } })
  on('command.register', (_, e) => { seen.push(`command ${e.name}`); return { value: { command: e.name } } })
  on('ui.open', () => { seen.push('open'); return { value: { isPlaced: true } } })
  on('session.start', (_, e) => ({ cwd: e.cwd }))

  await $.session.start({ cwd: '/repo', surface: 'terminal', isInteractive: true })
  expect(seen).toEqual(['tool track', 'command track'])
})

// What a 167-column terminal hands the hook.
const BESIDE = {
  plugin: 'todo-track',
  component: 'BesidePrompt',
  requestId: 'beside',
  props: { maxColumns: 20, floatRows: 9, floatColumns: 40, isWorking: false, view: {} },
} as const

test('the overlay is sized to its lines, wraps only long ones, and hides', async ($, on) => {
  mock.store(on)
  mock.clock(on)
  on('session.root', () => ({ value: '/repo' }))
  on('ui.render', ($, e) => {
    const { Text } = $.ui.resolve(e)

    return <Text>engine</Text>
  })
  const frame = async (props: object = {}) => {
    const ui = await $.ui.mount({
      ...BESIDE,
      props: { ...BESIDE.props, ...props },
      surface: 'terminal',
    } as typeof BESIDE & { surface: 'terminal' })
    const float = (await ui.findAll({ type: 'Box' })).find(
      box => box.props.position === 'absolute',
    )?.props
    const lines = (await ui.findAll({ type: 'Text' }))
      .map(text => text.text)
      // The engine's stand-in below is found too.
      .filter(text => text !== 'engine')
    await ui.unmount()

    return { width: float?.width, height: float?.height, bottom: float?.bottom, lines }
  }
  const add = (...titles: string[]) =>
    $.tool.call({ tool: TOOL, items: titles.map(title => ({ title })) } as never)

  expect((await frame()).lines).toEqual([])
  await add('Short')
  // Mark, space, title, and the frame's four columns.
  expect(await frame()).toEqual({ width: 11, height: 3, bottom: 6, lines: ['○ Short'] })
  await add('Clean up the orphan compositions in the cluster')
  expect(await frame()).toEqual({
    width: 38,
    height: 5,
    bottom: 4,
    lines: ['○ Short', '○ Clean up the orphan compositions', '  in the cluster'],
  })
  await add('A', 'B', 'C', 'D', 'E')
  const full = await frame()
  expect(full.height).toBe(9)
  expect(full.bottom).toBe(0)
  expect(full.lines.at(-1)).toBe('+2 more, /track shows all')
  expect((await frame({ floatColumns: 12 })).lines).toEqual([])

  await $.command.run({ command: 'track', args: 'hide' } as never)
  expect((await frame()).lines).toEqual([])
  await $.command.run({ command: 'track', args: 'show' } as never)
  expect((await frame()).height).toBe(9)
})
