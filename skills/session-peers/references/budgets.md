# Manage supervised reply budgets

- A Claude session binding a Codex buddy whose shim is running gets a TOTAL
  of 100 replies by default; `--replies N` (1..500) sets another. A total
  above 20 needs a shim started from this peers.py. The total is what this
  binding may receive, counting every delivered reply (the default first three included),
  across sequences (another peer, a direct Codex turn, 30 idle minutes) and
  shim restarts. It is never replenished; once spent, the default cap of 3 per
  sequence applies again until you raise the total (below). It is bound to this session and that buddy, and a
  thread carries one owner's total at a time. A second owner is refused while
  the first is live or unverified. `buddy clear` or binding another buddy revokes
  it and fails, keeping the binding, if the revoke cannot be written; `budget reset`,
  `up` and `restart` leave it. `buddy` shows "replies left". An explicit
  `--replies N` exits 1 unless a running (or attachable) shim is proven to read
  it: `peers.py restart <uuid>`, then bind again. The default is best-effort:
  with no running shim, an older shim, or another owner's total, the bind
  succeeds without it, with a warning, and `buddy` reports "no buddy reply
  total recorded" (`reply_total_recorded: false` in `--json`). With no running
  shim, a rebind that keeps an already recorded total does not warn; capability
  and conflict warnings still apply when a shim runs.

**Dead-owner reclamation.** Binding can replace a verified-dead owner's total,
or an owner's total when a complete configured-registry scan proves it unregistered.
Missing/unreadable registries, malformed records and unavailable process probes
cannot prove absence or death. The command reports evidence for each holder.
Reclamation starts a fresh successor binding and retires only the old total's
metadata; it preserves unrelated buddy settings. A stale clear cannot revoke a
successor's grant, and a retry never replenishes that binding's spent replies.
A busy retired-owner lock refuses the bind without changes; retry later.

**Raising an exhausted total.** A Claude session does this without asking the user,
only for its own bound Codex buddy at "replies left: 0" and user-requested work that
still makes progress: bind the same buddy again with the current total plus 100, at
most 500.

```bash
<this skill's directory>/scripts/peers.py buddy set codex:<full-uuid> --replies 200
```

The binding keeps its spent count and the higher total, so 100 of 100 becomes 100
of 200. Repeat `--uses` if you narrowed them. `budget allow` and `budget reset` do
not change this total. When 500 are exhausted, tell the user.

**Longer loops.** A bound Codex buddy's total usually covers a whole working
session. For another peer, or a buddy bound without a total, raise the reply
cap for a user-requested loop instead of resetting it every round:

```bash
<this skill's directory>/scripts/peers.py budget allow buddy --replies 10
```

`N` is the total for the current sequence (maximum 20); repeating a grant does
not replenish it. Raising it may deliver a held reply at once.

- The allowance ends with the sequence: another peer's request, a direct Codex
  turn, a reply more than 30 minutes after the previous one, `budget reset`, or
  `up`. `peers.py restart <uuid>` keeps a still-valid grant and the replies
  already spent; it never replenishes.
- Reset before granting, never after: a reset drops the grant. `budget reset`
  then `budget allow` back to back is safe.
- `allow` exits 1 unless the running shim's state proves it reads grants (a
  shim keeps the code it started with). Run `peers.py restart <uuid>`, then
  grant again.

- **Reply budget**: the shim delivers at most 3 consecutive replies to one peer,
  each within 30 minutes of the previous one (turn time counts). Your new
  message does NOT reset it: an unattended loop also sends one every round, so
  that is the pattern the guard stops. A direct Codex turn, a request from
  another peer, a reply more than 30 minutes after the previous one,
  `peers.py budget reset <name|uuid>`, or a fresh `up` resets the sequence.
  A blocked reply is HELD, not lost: the latest one per peer is kept (mode-0600
  state, never the log) and `budget reset` releases it, marked
  `[held reply, in reply to message <msg_id>]`, once the shim is up. Any other
  reset discards it, and the shim purges it from its state 30 minutes after
  holding it (a frozen reply, below, is neither purged nor discarded by them).
  The shim emits a correlated `failed` status
  (surfaced only when the requester tracks the originating message) and one
  plain, non-replyable notice per sequence naming the reset command.
- **Held replies and the buddy channel**: when the requester's buddy channel
  lists this thread, a held reply released by `budget reset`, `budget allow` or
  a binding grant goes through the [channel route](channels.md#buddy-traffic)
  once. Its budget is spent only after a definite delivery. A definite failure
  after the history entry is retried as the same entry, with no second history
  or journal entry. Restart recovery itself sends nothing; a held reply it
  finds already published is handed to the normal retry, as the same entry.
- **Frozen reply**: when the outcome is uncertain (the frame may have arrived),
  history shows `unknown` and the reply is kept with no budget spent. Newer
  automatic replies to that requester are blocked (dropped, not queued); each
  of the requester's own turns gets a status and the first also one notice. The freeze survives the idle window, a peer
  change and restarts, and the 30-minute purge skips it. Only an explicit
  `budget reset`, or `budget allow` for that requester, ends it: the frozen
  reply is discarded without being re-sent and history keeps `unknown`.
  `buddy set --replies` does not discard it. Discarding a non-frozen held reply
  after publication records `refused: held reply discarded (<why>)`. Reset and allow apply and
  save before deleting their marker, so a crash redoes or keeps the result. The
  shim remembers the reset marker it applied, so a marker it cannot delete is
  applied once, not again on every poll; a new `budget reset` writes a new
  marker and applies.
- **Known race** (not closed): `budget reset` reads the thread's state file and
  writes it back (`budget allow` writes only its marker). If the shim saves in
  between (a held reply's phase, or its processed-turn record) and then crashes
  before its next save, the restarted shim reads the older state and can retry a
  frame already sent or replay a delivered turn. The window needs a shim crash
  right after such a save; avoid running `budget reset` while a reply is
  mid-delivery.
- **Limits**: an ordinary (not held) answer is delivered at most once. Crash scope:
  see [buddy traffic](channels.md#buddy-traffic).
- **Supervised multi-round work** (a user-requested review loop): first run
  `peers.py list`; a target showing `not registered` with no `shim <pid>` has no
  reply route, so run `peers.py up <name|uuid>` before sending. Then grant
  the loop's total with `peers.py budget allow <name|uuid|buddy> --replies N`
  (see [the core buddy rules](../SKILL.md#buddy)), or run `peers.py budget reset <name|uuid>` before every send
  from round 4 on: a reset zeroes the count, so the cap trips again three
  replies later. Grant or reset only for a loop the user asked for, never to
  prolong an unattended one.
