---
name: todo-track
description: Explains and operates the todo-track mod for Claude Code, an overlay and pane listing what the user asked for in this project (in progress, waiting, next, done), kept across sessions. Use when the user asks about their request tracker, wants a request queued, ticked off or cleared, or the overlay or `/track` command is missing. Triggers include "/todo-track", "/track", "request tracker", "what did I ask you to do", "add this to my tracker".
---

# todo-track

This folder is both a skill and a Claude Code mod. The mod (`.claude-plugin/`, `hooks/`) draws a floating overlay (right side, above the prompt) and a pane, adds the `/track` command, and gives Claude the `mcp__todo-track__track` tool. It is Claude Code only: other agents can read this file but have no overlay, command, or tool.

## Use it

| The user wants | Do |
|---|---|
| See open items | Nothing: the overlay shows them, sized to the list, while any item is open. In a terminal it needs the fullscreen layout, which limits it to about 40 columns by 9 rows above the prompt; it cannot sit in the top corner. |
| Hide or show the overlay | `/track hide`, `/track show` (remembered for every session) |
| See the full list, with done items | `/track` opens it in a side pane |
| Queue a request themselves | `/track add <text>` |
| Clear finished items | `/track clear` |
| Finish or reopen an item | Press the mark beside it in the pane (the overlay takes no clicks) |
| Know what is open | Call `mcp__todo-track__track` with no arguments and report the items |

The mod's own system prompt section tells Claude when to add and move items. Follow it; do not keep a second list.

The list is stored per project root on this machine and shared by sessions in that root. Each git worktree has its own list. The newest 50 done items are kept.

## If `/track` or the tool is missing

1. If this was just installed, run `/reload-plugins` or start a new session.
2. Installed in a project's `.claude/skills/`, the mod loads only after the user accepts the workspace trust dialog. A user-level install (`-g`) has no such step.
3. Run `claude plugin list` and look for `todo-track@skills-dir`. If it is absent, check that the installed folder still has `.claude-plugin/plugin.json` and `hooks/`, and that managed settings do not block skills-directory plugins.
4. An older Claude Code may not support mods. This one was tested on 2.1.358.

Do not imitate the overlay with a file or a chat list when the mod is unavailable; say it is not loaded.

## Developing

From this folder: `claude plugin validate .` and `claude plugin test .`
