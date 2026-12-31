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

const BESIDE = {
  plugin: 'todo-track',
  component: 'BesidePrompt',
  requestId: 'beside',
  props: { maxColumns: 20, floatRows: 30, floatColumns: 120, isWorking: false, view: {} },
} as const

test('the overlay grows with the open items and hides on request', async ($, on) => {
  mock.store(on)
  mock.clock(on)
  on('session.root', () => ({ value: '/repo' }))
  on('ui.render', ($, e) => {
    const { Text } = $.ui.resolve(e)

    return <Text>engine</Text>
  })
  const frame = async () => {
    const ui = await $.ui.mount({ ...BESIDE, surface: 'terminal' })
    const boxes = await ui.findAll({ type: 'Box' })
    const float = boxes.find(box => box.props.position === 'absolute')?.props
    const footer = await ui.find({ type: 'Text', text: /done/ })
    await ui.unmount()

    return { height: float?.height, bottom: float?.bottom, footer: footer?.text }
  }

  expect(await frame()).toEqual({ height: undefined, bottom: undefined, footer: undefined })
  await $.tool.call({ tool: TOOL, items: [{ title: 'A' }] } as never)
  expect(await frame()).toEqual({ height: 4, bottom: 26, footer: '0 done' })
  await $.tool.call({ tool: TOOL, items: [{ title: 'B' }, { title: 'C', status: 'done' }] } as never)
  expect(await frame()).toEqual({ height: 5, bottom: 25, footer: '1 done' })
  await $.tool.call({ tool: TOOL, items: Array.from({ length: 20 }, () => ({ title: 'x' })) } as never)
  expect(await frame()).toEqual({ height: 15, bottom: 15, footer: '+10 more, 1 done' })

  await $.command.run({ command: 'track', args: 'hide' } as never)
  expect((await frame()).height).toBe(undefined)
  await $.command.run({ command: 'track', args: 'show' } as never)
  expect((await frame()).height).toBe(15)
})

test('the overlay leaves most of the transcript clear at common widths', async ($, on) => {
  mock.store(on)
  mock.clock(on)
  on('session.root', () => ({ value: '/repo' }))
  on('ui.render', ($, e) => {
    const { Text } = $.ui.resolve(e)

    return <Text>engine</Text>
  })
  const widthAt = async (floatColumns: number) => {
    const ui = await $.ui.mount({
      ...BESIDE,
      props: { ...BESIDE.props, floatColumns },
      surface: 'terminal',
    })
    const boxes = await ui.findAll({ type: 'Box' })
    await ui.unmount()

    return boxes.find(box => box.props.position === 'absolute')?.props.width
  }

  await $.tool.call({ tool: TOOL, items: [{ title: 'Short' }] } as never)
  // Mark, space, title, and the frame's four columns.
  expect(await widthAt(167)).toBe(11)
  await $.tool.call({ tool: TOOL, items: [{ title: 'long '.repeat(30) }] } as never)
  expect(await widthAt(167)).toBe(44)
  expect(await widthAt(80)).toBe(40)
  expect(await widthAt(30)).toBe(undefined)
})
