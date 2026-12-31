export type Status = 'doing' | 'waiting' | 'next' | 'done'

export type Item = {
  id: number
  title: string
  status: Status
  note?: string
  doneAt?: number
}

export type List = { lastId: number; items: Item[] }

declare module 'claude-code' {
  interface PluginState {
    'todo-track': { list: Shaped<List>; isHidden: boolean }
  }
}
