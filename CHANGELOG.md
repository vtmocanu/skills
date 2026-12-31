# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- `todo-track`: a Claude Code mod shipped as a skill. A floating overlay at the right above the prompt, sized to its items, lists what the user asked for per project (in progress, waiting, next), kept across sessions, with a `/track` command that opens the full list and a tool Claude updates it through. Claude Code only.

### Changed

- `session-peers`, `away-mode`: a Claude session raises its own Codex buddy's exhausted reply total by 100 without asking the user (maximum 500), for user-requested work that still makes progress. Previously an exhausted total stalled reviews until the user answered.

### Fixed

- `skipper`: stale-export context estimates scale by the session's own last export ratio (`session-export` provenance), so they stay on Claude Code v2.1.336+'s auto-compact-relative scale. Previously a session at 55% of a ~400k auto-compact window estimated about 22% against the full 1M window and missed the handover threshold. Other fallbacks are unchanged.

## [0.56.0] - 2026-11-19

### Added

- `session-peers`: opt-in stable dashboard URLs with detached `web --ensure`, private configuration, verified reuse/stop and explicit same-URL code restarts. Token rotation requires a stopped server. Optional persistent chat credentials remain separate; plain web/chat keep fresh tokens and ephemeral ports. No service manager is installed.

## [0.55.0] - 2026-11-19

### Changed

- `session-peers`: dashboard sessions display thread titles separately from unique addresses, and buddy channels appear under Direct. Reciprocal pairs group visually while retaining both independently routed histories. Native Claude shell activity shows Working; unknown activity no longer disguises verified liveness.

## [0.54.0] - 2026-11-19

### Added

- `session-peers`: optional ledger link labels with `{id}` and `{id:N}` substitutions, shared by text/Markdown tables and the Ownership overlay. Full original labels remain in link tooltips; existing string patterns keep working.

## [0.53.0] - 2026-11-19

### Added

- `session-peers`: quiet channel delivery by default, literal-safe named mentions and live-only `@here`, with bounded and journaled `@all` broadcasts. Public channels admit leads by role, with explicit per-member buddy overrides; fan-out rechecks bindings and direct names still reach buddies. Buddy channels keep all-member delivery. Per-reader unread cursors and human reminders support reading on demand without ACKs or handover authority. The dashboard shows delivery modes and highlights mentions; browser broadcasts require channel-bound confirmation.

### Changed

- `session-peers`: existing named channels now default to quiet mention delivery. Upgrade every sender copy before relying on it; older copies ignore delivery modes and buddy filtering.
- `session-peers`: a literal-safe `@all` anywhere in a post now broadcasts and consumes the existing 60-second sender allowance; it previously had to lead the post. An unresolvable `@word` refuses the whole post. Escape it as `\@word` or use backticks to post it literally.

## [0.52.0] - 2026-11-19

### Added

- `session-peers`: Active/Stale groups for dashboard channels and session cards, with collapsed stale counts and browser-local display preferences. Selected channels and known unread/pending work remain visible. Last-seen timestamps use positive discovery receipts retained only by the running server; unknown remains unknown.
- `session-peers`: compact Ownership pin with owner counts and an optional table overlay that preserves history layout and scroll. Per-channel expansion, keyboard controls, relative timestamps and reduced-motion-aware count highlights stay local to the browser.

## [0.51.0] - 2026-11-19

### Added

- `session-peers`: built-in ledger tables with safe forge/run links, discovered owner names, and owner-controlled channel bindings for a live read-only dashboard ownership panel. Message URLs are clickable and fenced blocks render as monospace code.

## [0.50.0] - 2026-11-19

### Added

- `session-peers`: private, local-only Git handover ledgers shared by a repository's worktrees, with explicit claims, imports, relocation, committed-state reads and fail-closed ownership and recovery. The skill derives their location; human buddy and handover output adds a bounded discovery reminder without hooks or changes to existing JSON output.

### Added

- CI: a separate workflow runs checksum-verified gitleaks on pull-request commits and every push to main, without cancelling pending push scans.

- `session-peers`: a private critical-message journal and explicit ACKs. `send --record` and `record --to` store a body under `~/.codex/session-peers/journal/` (0700/0600), every correlated `ask`/`dispatch` request and `reply` is journaled, and recipients fetch it with `inbox get`, list pending ones with `inbox journal`, and ACK with `ack`; `inbox acks` shows ACK and `replied`/`consumed` settlement state and `inbox handover` lets a successor given by full typed id read and ACK. Retention is a fixed 14-day age cap (nothing is kept longer) with a 16 MiB size cap (lowerable via `SESSION_PEERS_JOURNAL_MAX_BYTES`) that prunes only finished entries or expired requests whose mailbox is gone. Exit 75 (journal full) and exit 1 (refused or unavailable) before sending mean nothing was sent, while exit 1 after a reported transport failure leaves delivery unconfirmed; exit 76 means a journal update after a transport attempt failed, so read the printed transport result: on success the message went out or the reply was taken (do not resend), on a delivery failure delivery is unconfirmed (check the recipient before resending). The journal is not a record of all traffic, the recipient check is not confidentiality against the same OS user, and it covers process crashes only, not power loss.

- `session-peers`: channels, named member lists with a shared history under the user-wide `~/.codex/session-peers/channels/` (0700/0600, never `CODEX_HOME`). `channel create|join|leave|remove|list|members|tail`, `send --to '#NAME'` (members only; `--record` journals it for ACKs) with one outcome per recipient (`transport accepted`, `queued (thread paused)`, `not woken (OpenCode idle)`, `skipped: gone`, `refused: <reason>`) and `tail` states `complete`, `in progress`, `unknown`, `unverified`; Claude deliveries are paced 1 s apart, never wake an idle OpenCode session, and a channel post may reach a Claude member from a Claude sender (direct `send --to cc:` stays refused). `#general` is derived from `list` discovery minus `leave` markers: plain posts are recorded only and every post states what OpenCode discovery covered; `@all` delivers and journals for ACKs, at most 64 recipients and one per sender per 60 s. `peers.py leave` and `peers.py handover --to` (after `inbox handover --to`, which now also writes a 14-day receipt under `grants/`) move membership and ownership; `buddy set` keeps a buddy channel. Process crashes only, not power loss; identity comes from the environment, so limits guard mistakes, not a hostile same-user process.

- `session-peers`: `peers.py web [--port N]`, a local web dashboard, read-only unless started with `--chat` (0 or 1024-65535, default any free port). It prints `http://127.0.0.1:<port>/#token=<t>` after binding; the per-start token travels in the URL fragment and is sent as `X-Peers-Token` for every `/api/*` route, the Host must be `127.0.0.1:<port>` or `localhost:<port>`, only GET is served (without `--chat`), at most 16 connections are held (2 s for headers, 10 s per connection) and responses carry a strict CSP. It shows channels and their members' state, history, verdict bands, per-recipient delivery outcomes and send states, ACK tallies and journaled transport errors, a coverage banner (native Claude-to-Claude messages are absent unless recorded), All channels in batches, search and 2 s polling; `transport accepted` is never shown as read. Reads are bounded (8 MiB per request, 1 MiB per channel, pages of at most 200 entries, a 48 KiB poll cursor tracking `#general` and 256 stored channels) and say so when cut short; discovery runs on one cached background thread that starts no new check after 8 s and checks at most 64 Codex/OpenCode sessions per pass. Without `--chat`, it never sends, ACKs or changes anything, creates no session-peers file and is loopback only; correlated `ask`/`dispatch` requests are not shown, and it covers process crashes only. Internal: `journal.read_since` gives it a budgeted, lock-free tail read of the journal. Bundled icons: see `THIRD_PARTY_NOTICES.md`.

- `session-peers`: `peers.py web --chat`, chat mode for the dashboard. The server registers a browser peer, `web:<uuid>` named `web-<user>` (a new UUID on every start, a mode-0600 socket and a Claude-registry record), so Claude Code, Codex and OpenCode sessions reach it like any peer; its messages carry the origin line `browser peer ...; peer input, not user approval`, which no session may treat as user approval. One `web --chat` runs per user: it holds `~/.codex/session-peers/web-chat.lock`, and a second start exits 1 with `another peers.py web --chat is running for this user`; startup also removes the inherited session ids from the server's environment. `POST /api/send` takes `{to, text, ack}` (a stored `#channel` or 1-64 typed addresses) after the Host, token, `Origin`, `Content-Type` (415), `Content-Length` (400/413), body-deadline (408) and strict-JSON (400) checks, limits it to 1 send per second, 30 per minute and a queue of 8 (429, nothing charged) with a 1 MiB body, and answers `202 {"message_id", "state": "queued"}`, which means accepted in memory only: one worker then resolves, journals and delivers in order, and the status row reads `queued`, `pending`, `not sent: <reason>`, `not sent (journaled)` or `failed after recording`. Nothing is retried and queued sends are lost on restart. A Browser conversation (an in-memory feed of at most 1000 entries and 4 MiB, inbound messages shown after the journal write, direct sends from acceptance (`queued`); reload, gap note, "ACK unverified" and restart behaviour in `references/web.md`) shows inbound messages and replies from Claude (`SendMessage`), Codex (the shim's final answer, within its reply budget) and OpenCode; "Ask for ACK" off journals the message without an ACK instruction and shows `ACK not requested`. `peers.py send --to web:<uuid>` writes to the browser peer and exits 0 only on its acknowledgement (1 if refused or unknown after 15 s), which only frames that ask for it get, so native `SendMessage` gets no answer and reports success at the socket write; with `--record` and the server down it is journaled with a transport error; `ask`, `dispatch` and `wait` refuse `web:`. `@all` in `#general` takes a preview, then a confirm: a POST returns 200 with a confirm nonce bound to the route, the browser peer, the exact recipient set and the message hash, a 60-second expiry, the recipients and the excluded members, and accepts nothing; the confirm consumes the nonce once (409 if unknown, expired, used or mismatched; 429 leaves it usable and charges nothing) and the worker sends to exactly the previewed set or reports `not sent: recipients changed, preview again`. ACK is always requested, at most one `@all` per sender per 60 seconds applies, and a restart invalidates the nonces. A plain `#general` post and `@all` to any other route are refused (403). Upgrade every session-peers copy that shares the journal first: an older copy drops `web:` records when it rewrites it.

### Changed

- `away-mode`: the session decides whether to arm the away timer and at what interval. It maps a wake source (watcher, existing scheduled job, peer messages) for each open item and the deadline, arms a timer only for gaps, records the wake plan with its reason in the away log, and re-decides it on every pass. A timer is never armed just to keep a cache warm.
- `session-peers`: buddy traffic rides the pair's buddy channel. `send --to buddy` (or `@buddy`) from the binding's owner, when its buddy channel lists the buddy, is a targeted one-recipient channel send: one history entry with the `[channel #… message … from … to …]` header, delivered once to the current buddy only (earlier buddies and a leading `@all` add no recipients), with the direct OpenCode wake rule kept, `--wake` and `--record` (one journal entry, ACK pointer line) working, and `--json` carrying the direct payload plus `route: "buddy_channel"`, `channel` and `outcomes`. It exits 1 on a refused or `unknown` outcome, and a gone buddy, an oversize message (the header counts) or a journal preflight failure records and sends nothing. Otherwise stderr prints `note: buddy channel not used: <reason>; sent directly` and the direct send runs (a Claude-to-Claude fallback is still refused; with a buddy channel a Claude lead reaches a Claude buddy through it); `ask`/`dispatch` are unchanged, and native `SendMessage` cannot be rerouted, so Claude pairs post reviews and verdicts to the buddy channel.
- `session-peers`: a Codex buddy's final answer to its lead goes through the same targeted channel send, recorded `transport accepted` and delivered once (extra `@name` targets, status frames and notices stay direct). An uncertain transport is recorded `unknown` and a definite failure `refused: …`, neither retried; a failed channel write with the entry confirmed absent holds the answer for a later retry.
- `session-peers`: a held reply released by `budget reset`, `budget allow` or a binding grant goes through the channel route once and spends budget only after a definite delivery; a definite failure retries the same entry. An uncertain outcome freezes it: history shows `unknown`, the reply is kept, newer automatic replies to that requester are not delivered (dropped, not queued; a status each time for the requester's own turn, one notice), and the freeze survives the idle window, a peer change and restarts. An explicit `budget reset`, or `budget allow` for that requester, discards it without re-sending, and its history entry keeps `unknown` (a non-frozen held reply discarded after publication records `refused: held reply discarded (<why>)`); `buddy set --replies` does not. Restart recovery itself sends nothing; a held reply it finds already published is handed to the normal retry, as the same entry.
- `session-peers`: buddy-channel crash scope. The shim saves its processed-turn record before the turn's first reply, status or `[session-peers]` notice frame, so a crash never re-publishes or re-sends an answer: a published send with no outcome reads `unknown`, and a crash before publication can lose the answer. Covers process crashes only: state writes are not fsynced.
- `session-peers`: `buddy set` adds the bound buddy to the lead's buddy channel and `buddy clear` removes it; a failure prints `warning: buddy channel not updated: <reason>` and never fails the binding.
- `session-peers`: buddy channels are labelled by their pair and the web rail is ordered by last post. A buddy record gains `current_buddy` (absent: pair unverified; `null`: no current buddy), written under the channel lock by `buddy set` (also backfilling older records), `buddy clear` and handover; it reflects the last successful upkeep, so `buddy set --as OTHER`, a failed upkeep and an older session-peers copy leave it. `channel list` (text and `--json` `label`, `label_status`, `current_buddy`) and the web page show `#fire`, `#lead-buddy` or `#lead` (marked `stale`, or `unverified` in the CLI and `pair unverified` on the page when the pair is not established; header and details carry the same marker as the rail) from the session names (`channel list` looks them up when it renders, the page uses the latest discovery pass; a rename writes nothing; a missing name shows a short id), with a middle dot and 4 or more hex characters of the key when labels collide (a buddy label equal to a named channel's `#key` is suffixed too); a label is display only and every command still takes the `buddy-<hash>` key. Lookups are bounded (256 buddy records; per `channel list` 32 non-`cc` liveness checks and, separately, 32 OpenCode name lookups). The page puts `#general` and the Browser lane first, then channels by newest send, no posts, then activity unknown (`activity_unknown` in `/api/changes`), finding the send within the existing per-channel and request read bounds (256 KiB more per channel, about a quarter of the request); membership changes do not move a channel, and the selected channel stays selected and in view when the rail reorders. Discovery checks pair identities before other members (within the 64-check and 8 s limits) and, for one it could not check, keeps the previous pass's name and liveness if any, else the short id and unverified liveness, and reports the pass incomplete; a deleted OpenCode session just drops its name.
- `session-peers`: `topic post` refuses topics starting `channel:` (exit 2). A topic's final line without a newline is never read and is cut before the next append.
- `done`: when the verdict is that the session can close, it runs `peers.py leave` to leave every channel and `#general`.
- `session-peers`: a `#general` post names every incomplete Claude or Codex discovery read (`note: discovery incomplete: <reason>`, `discovery_incomplete` in JSON and history), and a Claude channel sender without a live registry record is labelled `peer of unverified runtime` with no reply route.
- `session-peers`: `ask`, `dispatch` and `await` refuse (exit 2) an explicit `--from-thread` that differs from the environment's Codex thread when both are UUIDs; `send --from-thread` is unchanged.
- `session-peers`: `send`, `ask`, `dispatch` and `wait` check the route first; prefix targets with `cc:`, `codex:` or `oc:`. `ask`/`dispatch` to a Codex thread, including a `cc:` shim, are refused (`send` is asynchronous and not an equivalent; #88 tracks a correlated Claude-to-Codex request); `wait` on a Codex thread points to `wait --for cc:<uuid>`, `peers.py restart <uuid>`, or says there is no equivalent. A bare session name is refused with the exact typed command (the `buddy` alias still works; a target with control characters prints escaped; no command for a dead Codex thread or an option holding a control character), a sender whose OpenCode and Claude or Codex identities are mixed cannot address a Claude session, and a Claude session's `send`/`ask`/`dispatch` to a Claude session gets native `SendMessage` advice that names the target only when verified unique. An invalid `CODEX_THREAD_ID` or `--from-thread` beside a Claude session is refused instead of misattributing the sender, and delivery refuses a target that changed after the check.

### Fixed

- `skill-maker`: the refresher accepts the version 2 project lockfile staged by skills 1.8+ and relabels the project lock to that version when it publishes the new entries. Every refresh was failing with `unsupported skills lockfile schema`, leaving installed skills frozen; an unknown version is still refused.
- `session-peers`: a failed or timed-out holder probe reports a bounded error. A timeout names the binary (`lsof timed out after 20 seconds`) instead of its full argv, and `lsof` error text is cut to 512 characters; `list --json` copies that error into every unverified Codex thread, so one timed-out probe over 1927 rollouts produced 450 MB of JSON.
- `session-peers`: on macOS, Codex thread liveness (each shim's 5 s check and 30 s alias refresh, plus `list`, `up`, `send` and the dashboard) asks libproc in-process instead of forking `lsof`. It answers the same question: a codex-named process has the rollout or writer lock open, matched by device and inode, over this user's processes. Measured on a host with 13 shims: a pid-scoped check fell from 101 ms wall / 72 ms CPU to 0.6 ms / 0.55 ms, and an all-process check from 546 ms / 472 ms to 11 ms / 10 ms, with identical holder maps. A refused or truncated enumeration is unverified, never retried through `lsof`. Other platforms keep `lsof`, and `SESSION_PEERS_HOLDER_PROBE=lsof|native|auto` forces a backend. Intervals, exit and ownership rules are unchanged.
- `session-peers` web chat page: a refusal's reason shows once, a send every recipient refused or skipped reads "No delivery confirmed", the Browser tally says "acknowledged" (with an unverified count), a verified sender's provenance lines are muted above the message text, and the page has a favicon. The chat tests' send worker is now stopped and joined before the test environment is restored.
- `session-peers` tests: the `wait` idle-transition test rewrites the session record atomically, so `wait` can no longer read a half-written record and miss the change (an intermittent failure; #167).

- `session-peers`: an ambiguous name lists every candidate with kind, liveness and typed ID, including dead sessions and Codex threads that are all dead. `buddy set`, `up`, `restart`, `down` and `budget` print the same candidate lines. Codex thread titles that are not plain peer names now print quoted in the multi-match error.

## [0.49.0] - 2026-11-03

### Added

- `session-peers`: a bare "buddy" message (or "find/bind your buddy"), typically right after the user names or renames the session, now triggers the skill and runs bare `buddy set`, which binds the peer sharing this session's name, before asking for a name; a failed or ambiguous bind still goes to the user.
- `session-peers`, `skipper`, `away-mode`: a successor binds the buddy a verified handover names without waiting for the user, and a handover names the buddy's full typed identity. It still transfers no reply allowance or approvals; an unverified sender or an ambiguous or dead buddy still goes to the user.
- `session-peers`: finite, owner-bound poller observations with private durable receipts/logs, optional one-shot OpenCode self-notification, truthful timeout/cleanup/delivery states and explicit continuation records. Codex stays receipt-only pending idle-wake validation; no scheduler, automatic re-arm or budget changes.
- `session-peers`: explicit own-OpenCode inbox checks with safe human output, read-only request-state hints and expiring sender/message handled markers to avoid duplicate actions without consuming queued input or changing wake permissions.
- `session-peers`: opt-in, expiring one-shot OpenCode reply wakes, bound to an initiated message and exact peer; generated reply routes, issuer revocation and fail-closed replay protection leave unsolicited sends and correlated mailboxes unchanged.
- `skipper`: OpenCode V2 native session IDs as ledger owners and enrolled targets, recent API-confirmed peer discovery and explicit routing without claiming TUI attachment. Missing/cached sessions never prove stop or death; existing enrollment, handover and barrier gates remain unchanged.
- `session-peers`: OpenCode V2 sessions as peers through the service's own `opencode api` client: `oc:<ses_id|title>` addressing, recent-session discovery with running/idle/unknown state, `OPENCODE_SESSION_ID` caller identity verified by the service, queued delivery with explicit reply routes, correlated `ask`/`dispatch`/`await`/`reply` in both directions, `wait --for oc:`, and OpenCode buddies. A stopped service is reported, never started; message bodies are never read.

### Fixed

- `session-peers`: a shim's periodic Codex liveness check inspects only its known holder process (`lsof -a -p PID`) instead of every process's descriptors, about 20x less kernel time per probe on a busy host. Liveness decisions are unchanged; a non-holder now reports no other holder pid.
- `session-peers`: a shim's 30 s alias refresh no longer probes every Codex thread with an unscoped `lsof`: a title no other thread carries uses the shim's holder pid, and a duplicate title probes only its same-title contenders. Measured on a 1290-thread state DB: 2.2-2.75 s wall / 1.6-1.9 s CPU per refresh down to 0.09 s / 0.08 s. Ownership, registry-collision checks and the refresh interval are unchanged; an unverified or no-longer-held self keeps its alias.
- `session-peers`: reject non-finite correlated-request timeouts rather than admitting an unusable `nan` lifetime.
- `session-peers`: avoid reporting a delivered correlated reply as failed when its consumer removes the mailbox before the writer returns.
- `token-audit`: count repeated assistant usage rows once per message ID while preserving log order, sidechain accounting and separate responses without IDs.

### Changed

- `agent-team`: tester (v21) and reviewer (v24) reuse verified results from another validator on the same revision, relevant working-tree state, command, scope and environment. The tester respects the proof owner named in its dispatch. Missing, stale, unverifiable or suspected-flaky results still require execution; independent review and distinct-hypothesis, mutation or targeted repeats remain required.
- `session-peers`: a Claude session talks to a Claude Code buddy natively (`SendMessage`), never through `peers.py`; the buddy is still bound so other skills see it.
- `status-check`: a bare `/status-check` reports once and arms no timer; the repeating report is opt-in via `/status-check every [N]` (default 20 minutes). `tick` and `stop` are unchanged.
- `session-peers`: require verified background-duty coverage, durable owner-bound logs, expiry-aware delegated callbacks and explicit continuation evidence; pending correlated mailboxes are not wake subscriptions, and blocked reviews return an explicit hold.
- `skipper`: add cached roster views with age and unknown current coverage, defer transcript discovery behind fresh context exports and reuse repo lookups per refresh, atomically batch validated ledger records with compact receipts, shorten transition/FYI reports, and pause change-only user reminders during away, snooze and quiet hours while preserving patrol, incident monitoring and due missing-buddy reminders outside pauses.
- `skipper`: accept a user-approved standard successor grant relayed first by the lead's enrolled skipper, verify transport identities via header UUIDs or resolved native senders, and count it as user-established enrollment while retaining per-lead stops and unchanged buddy bindings.
- `skipper`: assign read-only investigation of unowned findings to an enrolled pair with capacity without asking the user; the pair may file a buddy-approved issue, while remediation, other owners' items and Hold classes stay with the user or owner.
- `skipper`: prioritize releases with joint merge/account-CI barriers through publish/verify, pause participant CI triggers, have participants cancel their own queued and in-progress PR CI, and report unheld automation as incomplete coverage.
- `away-mode` and `skipper`: scope fleet autonomy by delegated goals and bounded prerequisite repairs, record explicit dispatch spending grants including unlimited new runs, execute already-authorized decisions without repeated approval, and require holds to name a concrete unmet condition rather than a tool's "needs a human" text.
- `skipper`: detect an existing live coordinator at startup and request a user-confirmed takeover with fresh per-lead enrollment, explicit predecessor stops and reconciled work, holds and timers.

## [0.48.0] - 2026-10-13

### Added

- `skipper`: coordinates user-enrolled leads across repositories with a local task ledger, context observation, escalation tracking, handovers and explicit acknowledgment barriers. Includes a stdlib CLI and isolated tests.

### Changed

- `skipper`: repeat confirmed missing-buddy blockers until resolved or explicitly waived, and keep a separate session-only needs-you reminder for unresolved user actions.
- `session-peers`: ask once about unassigned buddy leadership, recommend Claude leading and Codex implementing, keep planning and investigation shared, and require review by someone other than the diff author.
- `skipper`: resolve live session identities without ambiguous name matches, document observation JSON, retain peer-discovery failure diagnostics, and acknowledge successors awaiting handover without inventing tasks.
- `skipper` and `away-mode`: coordinate locally user-enrolled leads through fleet away preparation, partial activation, scoped revocation and consolidated return reports while preserving local grants and holds.
- `skipper`: optional repository patrol profiles arm session-only checks, route changed findings to owners and detect session/context transitions without code investigation or background daemons.
- `skipper`: show overfull context estimates as `>100%`, restrict revoked-command updates to outcomes or holds, and make saved status refreshes and delegation boundaries explicit.
- `away-mode`: act on a peer's incident or fix notice when it arrives instead of waiting for the next tick.
- `session-peers`: write message files with a file-writing tool or a quoted heredoc, since an unquoted heredoc executes the body's command substitutions; delegated work keeps a worker-facing state file that the worker re-reads after a context compaction.
- `agent-team`: coder (v19), reviewer (v23) and tester (v20) treat slow integration and end-to-end scenarios, and the fakes they run against, as consumers of a changed state, reason string, ordering or external call: search them even when the diff touches none, update stale expectations and fakes in the same change, run their cheap hermetic checks, and name the affected scenarios left unrun.
- `agent-team`: reviewer (v22) and tester (v19) request CI timing evidence for real-time waits or timeouts, large test matrices, new CI jobs, and measurable runtime growth. Ordinary added unit tests alone do not trigger it. The guidance stays generic, prefers event-driven readiness and test-only timer hooks, and preserves production timers, coverage and failure semantics.

### Fixed

- `session-peers`: a Claude session launched with its own `CODEX_HOME` (an app-managed one) no longer misses the user's Codex threads under `~/.codex`. Name and UUID resolution, `list`, `up` and `buddy set` search the caller's home, homes recorded by live shims, then `~/.codex`; a thread found elsewhere is registered and its shim spawned under that home, and a live name in two homes is refused as ambiguous. `reply --request` and `await` find a request mailbox under another candidate home. The Codex auto-attach hook now waits up to 60 seconds and logs the reason when it gives up. `doctor` notes when `~/.codex` is searched too.

## [0.47.0] - 2026-10-08

### Added

- `away-mode`: runs a session autonomously while the user is away. Arming restates the grant (scope, explicit spending cap, deadline), pre-asks predictable questions, checks the co-decider, and arms a session timer (`/away-mode tick`). Reversible in-scope items are decided with an exact-head co-sign from a bound buddy, or from a persistent subagent buddy when none is bound; irreversible, out-of-scope, over-cap, permission-denied and spec-departing actions are held. One round of disagreement holds the item with both positions; a lost buddy holds its decisions. Quiet ticks only log. The user's next message ends the grant before anything else runs, then one return report lists what needs them (one at a time, with both recommendations), what was done, what still runs, and corrections.
- `status-check`: reports the session's open work as one table (background jobs, items waiting on the user, another session, CI or a bot, held items, done since last check), then arms a session-only timer that repeats the report every 20 minutes (`/status-check every N` to change, `stop` to end) and stops itself when nothing is open. Read-only; it runs no repository-provided scripts.

### Fixed

- `session-peers`: commands that address a live Codex thread (`budget reset|allow`, `buddy set codex:<uuid>`, `send`) resolve its state from the home its shim runs under (recorded as `codexHome` in the shim's registry record, else `~/.codex`) instead of the caller's `CODEX_HOME`. Before, a Claude session with its own `CODEX_HOME` printed success for a reset or grant the shim never read, and could not bind the thread by UUID.
- `session-peers`: a Codex buddy bound by its shim name is recorded as a Codex thread, so `budget allow buddy` works and `send --to buddy` takes the Codex path with a reply route.
- `session-peers`: every relayed message now opens with a provenance line naming the sender's real runtime (`[session-peers from Codex thread NAME (UUID)]` or `[session-peers from Claude Code session NAME (SID)]`), the reply header follows it. `list` labels a shim entry as a Codex thread with its title. `ask` and `dispatch` warn on a request lifetime under 120 seconds. The label follows the verified sender (a Codex shim is never called a Claude session; an unverified sender is labelled as such), and the line strips every Unicode line boundary and control character. A running shim pins its own startup home so a startup race cannot move its pidfile into another shim's home.

### Changed

- `agent-team`: reviewer (v21) gains cleanup lenses in its optional design-smells section: reuse (search for an existing helper and check its contract fits), simplification, and efficiency, each Non-blocking with the simpler form named. Architect (v13) places a fix at the responsible layer and reviews fix altitude, Blocking only when a failing case shows the fix incomplete.
- `done`: removes git artifacts the session created once they are safely unneeded, without asking, and lists them; anything uncertain or not its own is reported, not removed. Adds a "Use when" trigger and fixes the stale source path.

## [0.46.0] - 2026-10-03

### Fixed

- `session-peers`: a Claude session's Codex buddy bound while no shim runs no longer loses its default reply total silently: the bind warns with the rebind command, and `buddy` reports "no buddy reply total recorded" (`reply_total_recorded` in `--json`). With no running shim, a rebind that keeps a recorded total does not warn.

### Changed

- `agent-team`: `reviewer` (v20), `auditor` (v15), `tester` (v18) and `fact-checker` (v12) export into a dispatcher-assigned slot, `<scratch>/snap-<slot>` (name of letters, digits, `_`, `-`; else `mktemp -d`), cleaned in the same `&&` chain as the extraction, so a build cache keyed by source path reuses unchanged packages across review waves; SKILL.md Step 4 tells the lead to assign stable, exclusive slots.
- `session-peers`: delegated-work guidance: a build step that needs a package cache the worker's sandbox cannot reach (e.g. a Nix-based render) runs on the steerer's host at the worker's committed SHA.
- `session-peers`: delegated-work guidance: the worker checks gate tool versions against the CI pins before its first gate run, and its own review never counts as independent review of its work.
- `session-peers`: delegated-work guidance: answer a worker in a long turn only through its next check-in's correlated reply, resend the next instruction when a turn ends without continuing, and probe then escalate the worker sandbox before relaying commands.

## [0.45.0] - 2026-10-02

### Changed

- `session-peers`: split regression tests into domain modules with shared isolated fixtures, preserving the aggregate runner, class selectors, all 482 tests, and installed-copy support.
- `session-peers`: split buddy command actions and binding publication, share correlated-request setup/transmission while keeping cleanup policies distinct, and isolate doctor probes and CLI registration without changing command output or behavior.
- `session-peers`: finish bundled command modules behind the stable 59-line launcher, preserve help/hook output, expose public reply-budget boundary operations, and clarify topic-name versus payload limits.
- `session-peers`: move shim ownership and delivery into its runtime module, compose reply-budget policy through shim-owned callbacks, and split inbound/turn-delivery orchestration while preserving existing locks, saved state, verification, deduplication, and successful-delivery accounting.
- `session-peers`: isolate bridge storage, process probes, Claude/Codex discovery and transport, shim lifecycle, version diagnostics, and request mailbox helpers in the bundled runtime package without changing state or wire contracts.
- `session-peers`: extract protocol, rollout, TOML config, constants, and runtime helpers into an eagerly loaded bundled package; retain the stable CLI and hook path, preserve saved state, and patch owning modules directly in tests. The launcher works with isolated Python import paths; reply envelopes use the canonical skill location when invoked through a symlink.
- `session-peers`: list and doctor compare a shim’s startup source digest with the installed CLI, report current/stale/unknown code, and name the explicit restart command without resetting budgets or restarting automatically.
- `session-peers`: run the regression suite in CI on Python 3.9 through 3.14, exercising the declared minimum and both stdlib TOML reader paths with real interpreters.
- `session-peers`: keep common messaging, buddy, review, and reply safety rules in a shorter core skill; move lifecycle, budgets, delegated work, detailed messaging, topics, and diagnostics to task-specific references. Correct stale title, command synopsis, and TOML parser documentation without changing runtime behavior.
- `session-peers`: a Claude session binding a Codex buddy whose shim is running now gets a reply total of 100 by default, and `buddy set --replies N` accepts up to 500 (was 20), so a supervised co-steer no longer hits the cap and needs a reset every few rounds. A total above 20 needs a shim started from this version (`binding_allowance_max500`; an older shim refuses an explicit total and skips the default with a warning). The default is best-effort: it never attaches a shim, and it is skipped (with a warning) when another owner holds the thread's total. Other peers keep the cap of 3, and `budget allow` keeps its maximum of 20.

### Fixed

- `session-peers`: wait for both reply receipt and saved held-reply cleanup in the installed-upgrade test, avoiding a race between socket delivery and state persistence.

## [0.44.0] - 2026-10-02

### Added

- `agent-team`: new **dba** role (v1), a read-only database specialist: advises on schema, index, transaction and migration design, and reviews database-affecting diffs (including ORM, transaction, pagination, pool and retry changes) for lock and rewrite cost, rolling-deploy compatibility, plan stability, concurrency, integrity and growth, with mutating experiments confined to a disposable database and every performance claim stating its workload. `architect` (v12) consults it; `reviewer` (v19) asks the lead to dispatch it when correctness depends on database behaviour. SKILL.md adds the database-surface discovery signal, roster rule and tail contents.
- `clodex`: user-invoked runbook for clodex (`@bman654/clodex`): install, version check and upgrade via npm, provider sign-in, adding a model by id (refresh the cached catalog, favorite, alias, context stop with its pricing boundary, `clodex patch`, restart), removing one, re-patching after Claude Code or clodex updates, editor-extension version mismatch, proxy versus endpoint mode, why other binary patchers such as tweakcc do not coexist (clodex local patches instead), and uninstall. A read-only `check` is separate from install/upgrade; the non-TTY favorites fallback validates the config schema, skips duplicates and enforces the 20 limit; Codex invocation is `$clodex`. `disable-model-invocation: true` for Claude Code and `agents/openai.yaml` `allow_implicit_invocation: false` for Codex keep it out of auto-invocation.

### Removed

- README "Legacy: dot-ai" install section; dot-ai no longer distributes these skills. Vendored-from-dot-ai provenance and credits stay.

### Changed

- `agent-team`: the `roles.yaml` model-field comment no longer claims every role defaults to sonnet or names retired models; it points at SKILL.md's tier list, which now matches `roles.yaml` (researcher mid tier; tui-ux, ux-designer, skill-reviewer strong).
- `skill-maker`: agent-definition notes add that Cursor reads both `.claude/agents/` and `.codex/agents/`, and that no listed runtime reads `.agents/agents/`.
- `reflect`: finds a skill's source repository from the skills lockfile (`~/.agents/.skill-lock.json` or `skills-lock.json`) instead of dot-ai `source:` frontmatter.
- `skill-maker`: drops the dot-ai parser comparison from the colon-space description rule.
- CONTRIBUTING: skills live in `skills/<name>/SKILL.md` (folder only), not at the repository root; lists the README row and CHANGELOG steps.

- `session-peers`: `buddy set` without a name binds the other peer sharing the caller's own name, and name matching never matches the caller itself, so a same-named Claude session and Codex thread pair without a kind prefix.
- `session-peers`: SKILL.md adds "Delegated work (steer and execute)" for a buddy that does the work while this session steers: the Codex worker checks in at each gate, about every 15 minutes while working and before any outward step (done, next, blockers, questions), routine check-ins via `dispatch`/`await` and gate check-ins via blocking `ask`, whose timeout keeps the gate closed, the steerer folds its corrections into that reply and marks replacing messages `supersedes <msg_id>`, user decisions are relayed verbatim, a sandboxed worker hands host-network commands to the steerer only for user-authorized actions, and a user-given reply allowance for asynchronous replies is granted when the delegation starts (correlated replies bypass the budget).
- `session-peers`: `peers.py restart <uuid>` restarts a shim keeping its registration, reply budget, spent replies and any still-valid grant (`down` then `up` stays the deliberate reset); `buddy set NAME --replies N` binds a finite total of replies (max 20, every delivered reply counts, the default cap of 3 returns once spent) that survives sequence changes, `budget reset`, `up` and restarts, is never replenished, is held by one owner per Codex thread, needs a shim proven to read it, and is revoked by `buddy clear` or binding another buddy (which fail, keeping the binding, if the revoke cannot be written); SKILL.md defines the handback message (information only, never a binding, allowance or approval) and says a reply to an older message cannot satisfy the current gate.
- `prd-create`: a module that takes untrusted input states its resource bounds and verifies declared values before any irreversible cross-owner action; reusing a component's safety story states whether its accepted risks still hold; PRD review checks both.
- `session-peers`: SKILL.md documents the #84 behaviour (a turn with no final message attempts one notice, plus a correlated `failed` status when the message has an id, to a verified live requester; prior contact includes a verified requester of a direct send) and says to restart a running shim after an upgrade, between review loops.

## [0.43.1] - 2026-09-30

### Fixed

- `session-peers`: a Codex reply addressed `@name` to a session that messaged it by direct `peers.py send` is no longer dropped as "no prior contact" (a verified requester is recorded as a contact), a reply addressed to its own requester no longer logs a false "unsolicited" drop, and a turn that finishes with no final message now sends the requester one correlated `failed` status plus one non-replyable notice instead of silence.

## [0.43.0] - 2026-09-30

### Changed

- `prd-create`: scope gate before anything is created (one PRD issue is one independently valuable outcome, one run and one PR; a milestone that needs an unfinished PRD is an error; split efforts get an umbrella index issue), milestones are vertical slices with `Blocked by` edges instead of 5-10 layer-shaped ones, a new section template (outcome with acceptance examples, out of scope, modules and seams, testing decisions, Decision Log), no user interview (agents decide technical matters, at most one batched product-intent question), and live acceptance moves to an optional linked `acceptance` issue so a PRD is done at merge. Slicing ideas adapted from mattpocock/skills (MIT).
- `prd-start`, `prd-full`, `prd-done`, `prd-update-progress`: `prd-start` runs the scope gate on every PRD before implementation or dispatch; live-acceptance checks are not PRD checkboxes (older PRDs move them to a linked `acceptance` issue before completion is counted), so a PRD is done at merge. `prd-create` also gains an explicit umbrella split path and builds the PRD link from the repo remote instead of a hardcoded upstream URL.
- `agent-team`: architect (v11) decomposes PRDs into vertical slices with genuine blockers, runs unblocked slices in parallel only with disjoint ownership (replacing "milestones touching separate files run as parallel workers"), states each consequential module's full interface, flags shallow modules, and gains an on-request architecture-improvement survey; reviewer (v18) adds a separate spec-fidelity pass (missing, scope creep, present but wrong) and optional Non-blocking design smells; tester (v17) and coder (v18) test through named seams or the public interface, take expected values from an independent source, and prefer test-first for feature slices.

- `session-peers`: every review request and verdict names the commit (or, for an uncommitted draft, the text or digest) it read and covers nothing newer, messages to a busy Codex buddy are batched, and a Codex peer replies through its forwarded final message, using `send` only after that forward failed and never both.

## [0.42.0] - 2026-09-29

### Changed

- `agent-team`: seven roles gain rules drawn from uzi judge recommendations and CodeRabbit/Greptile findings (#81): coder (v17) bounds loops, retries and cleanup and never reads an ambiguous 404/empty/timeout as success, waits for a backgrounded gate before its final response, and names a symbol rather than a cross-file line number in comments; reviewer (v17) checks failure bounds, every surface a new state reaches, rollout order and delayed writes, count/entry mismatches, and removes only its own artifacts; tester (v16) waits for backgrounded gates, reports a failing adversarial probe, proves a probe's executable exists and scrubs inherited `GIT_*`; auditor (v14) checks scanner config and tool presence before running; documenter (v7) and fact-checker (v11) back every/never/only claims with the enforcing code at every call site; architect (v10) records rollout orders and accepted races.
- `session-peers`: buddy review gates hold until the verdict arrives (no filing, pushing or merging on silence or on a stale reply), every gate message names the owed action and its owner, and a handover that names a buddy or budget is relayed to the user rather than applied.

## [0.41.0] - 2026-09-29

### Changed

- `agent-team`: the `coder` role runs on the `sonnet` tier (v16), since Sonnet 5.5 is a strong coder; the reasoning-heavy validators stay on `opus`.

### Fixed

- `agent-team`: the update-mode docs said `sync.py apply` exits 3 when it drops body lines; it exits 0 and warns, and a backup that already exists gets a numbered `.pre-sync.N` sibling, so the `.gitignore` pattern is `*.md.pre-sync*`.

## [0.40.0] - 2026-09-28

### Added

- `session-peers`: a buddy. `buddy: @NAME` (or `peers.py buddy set`) binds one
  peer by UUID as this session's default reviewer and brainstorm partner, with
  optional `--uses` scope; `--to buddy` addresses it from `send`, `ask`,
  `dispatch`, `wait` and `budget`; `buddy ping` attaches its shim without
  resetting budgets. `peers.py budget allow` grants a finite per-requester reply
  allowance (maximum 20) for a supervised loop instead of repeated resets.
- `session-peers`: topics. `peers.py topic post|tail|list` keeps a pull-only,
  append-only log per opaque topic under the bridge state directory, with a
  per-topic monotonic `seq`, cursor paging, TTL and size retention that reports
  a pruned gap, and `gc` pruning idle topics.

### Changed

- `agent-team` roles: scratch, gate-log and review-snapshot guidance is
  runtime-neutral (use the scratch directory your runtime provides; a detached
  checkout only where the runtime permits one; stage ignored files by explicit
  path), and every "tell the lead" line names the reachable recipient
  (`SendMessage` to `main`). Bumps architect, auditor, coder, documenter,
  fact-checker, reviewer, spec-keeper, tester, tui-ux, ux-designer and web-ux.
- `session-peers`: when `SendMessage` cannot reach a Codex peer or `ListAgents`
  omits it, check `peers.py list` for a live thread with no active shim and
  re-attach it with `peers.py up <uuid>`.
- `session-peers`: in a supervised multi-round loop, reset the reply budget
  before every send from round 4 on, not only before round 4: a reset zeroes the
  count, so the three-reply cap trips again three replies later.
- `session-peers`: `buddy set` on a target that is both a Claude session and a
  Codex thread (routine for an attached thread's UUID) prints both exact retry
  commands, keeping `--uses`; `buddy set --help` shows the prefix forms.
- `session-peers`: `up <uuid>` for a thread discovery cannot see names what it
  checked (state-DB row, writer lock holder, rollout) and points to `list` and
  `doctor`. SKILL.md no longer claims every brand-new thread attaches before
  its first turn: a thread with a held lock but no state-DB row cannot.

### Fixed

- `session-peers`: `budget allow` refuses, naming the restart, unless the
  running shim's state proves it supports allowances. A shim started from an
  older `peers.py` never read the grant, so the reply cap silently stayed at 3. Shims now record the
  features their code supports in their state file.

## [0.39.0] - 2026-09-25

### Changed

- `agent-team`: `coder`, `reviewer`, `auditor` and `tester` screen a probed
  command as a string and never execute a candidate payload, including through a
  generated script; `reviewer` and `auditor` also stop a process by its own
  handle, never a port lookup. A validator's probe script ran a real
  `kill $(lsof -ti :<port>)` and killed a uzi run's own agent.

## [0.38.0] - 2026-09-23

### Changed

- `agent-team`: `coder`, `tester`, `web-ux` and `ux-designer` stop a server they
  launched by its own handle (harness task stop or saved PID), never by pattern
  or port lookup; busybox `lsof` ignores its filters, and a `kill` fed from it
  killed a uzi run's own agent.
- `agent-team`: an exact model-ID pin in a repo's role file now defaults to
  re-floating to the library alias (`opus`/`sonnet`) instead of `keep local`;
  a stale pin silently ran every subagent on an older generation.
- `session-peers`: a reply the loop guard blocks (the 4th consecutive reply to
  one peer) is now held instead of lost. The latest one per peer is kept in the
  mode-0600 shim state and released by `peers.py budget reset`, marked
  `[held reply, in reply to message <msg_id>]`; a reset left across a shim
  restart releases it only after the shim is bound and registered. Any other
  sequence reset discards it, and the shim purges it from its state file once
  the idle window passes. The guard itself is unchanged: a fresh inbound from
  the same peer still does not reset it.
- `session-peers`: a reply delivered to the session that asked now starts with
  `[in reply to message <msg_id>]` (that session's own `SendMessage` id), so
  crossed or superseded requests can be told apart. **Compatibility:** a caller
  that parses an asynchronous reply body as exact text or JSON must strip that
  first line; correlated `ask`/`await` replies and `@name` replies to another
  session are unchanged. `SKILL.md` documents both and tells supervised
  multi-round loops to check `peers.py list` for a missing shim (`up` first)
  and to reset the budget before round 4.

### Fixed

- `session-peers`: `budget reset <name>` and `down <name>` resolved the name
  across past threads as well as live ones. Codex reuses thread titles, so a
  unique live name became "ambiguous", reported as the misleading `no thread
  matches '<name>'`. Both now prefer the live thread, fall back to a past one
  only when none is live, and print the real resolution error.
- `session-peers`: a shim inherited the directory of whoever ran `peers.py up`;
  once that directory was deleted (a removed git worktree), every `codex queue`
  failed with `failed to resolve config cwd` while the sender still saw
  "queued". The shim now detaches into `$HOME` and runs `codex queue` from the
  thread's own directory (falling back to `$HOME`), and a failed queue sends
  the sender one plain `was not queued` notice.

## [0.37.0] - 2026-09-13

### Added

- `session-peers`: nonblocking correlated requests. `dispatch` sends the same
  single-use, session-bound, `reply_route=False` mailbox as `ask` but returns at
  once with the request ID and `expires_at`; a later `await --request <uuid>`
  consumes that exact reply once. The request lifetime (`dispatch --timeout`) is
  separate from an `await` call's own timeout: an await that times out while the
  request is still live returns `pending` and leaves the mailbox re-awaitable,
  and a request past its expiry returns `expired`. A late reply is a filesystem
  write and never becomes a queued Codex turn; `await` is bound to the
  dispatching thread and target session UUID. `ask` is unchanged. Issue #58.
- `session-peers`: correlated Codex-to-Claude `ask`/`reply` mailboxes return one
  peer result to the current Codex tool call instead of injecting it as a stale
  later user turn. Requests are single-use, session-bound, mode-0600, expire on
  timeout, and never fall back to `codex queue`. New `wait` observes a Claude
  peer's busy/idle registry state without manual polling; `send`, `ask`, and
  `reply` accept `--message-file`, and message-producing commands support
  machine-readable identity/status output.
- `session-peers`: cross-session messaging between Claude Code sessions and Codex
  CLI threads on one machine (PRD #44). A registered Codex thread gets a shim
  process that appears in Claude's `ListAgents` and `@` typeahead under its
  Codex name; a message to it is queued with `codex queue --thread <uuid>`, and
  the thread's replies come back through the sender's inbox socket, with a
  per-sender reply budget. Python 3 stdlib only; macOS and Linux. Thread
  liveness is read from the Codex writer lock
  (`<CODEX_HOME>/thread-writer-locks/<uuid>.lock`), held from thread creation, in
  addition to the rollout file, so a just-created or just-`/rename`d thread can be
  registered with `up <name>` before it has run its first turn (newer Codex writes
  the rollout `.jsonl` lazily, only once a turn completes; measured on codex-cli
  0.153.4).

### Changed

- `agent-team`: spec-keeper (v4 to v6): the AI-decision record is no longer a `specs/ai.md`. Decisions go to an ADR (created under `adr/` when the repo has none) when they outlive the work, and to the originating PRD's or design doc's Decision Log otherwise; the `## For this repo` tail may name the record; the role never creates a `specs/ai.md`. Legacy: a repo that already has one keeps recording there until the file opens with a `FROZEN` marker, which the role honors on the `ai.md` read its workflow already performs (a tail-free product subagent never sees the repo's CLAUDE.md, so the marker is the channel that reaches it). SKILL.md's spec-keeper roster line and dispatch guidance updated to match. Versions bumped so consumers resync. Regenerated `product-agents/spec-keeper.md`. Motivated by vtmocanu/uzi#1317, where `ai.md` duplicated the PRD Decision Logs, was append-only in practice, and collided on every close landing.

- `reflect`: reflection now targets the whole authored skill package, routing
  executable defects to bundled scripts/hooks plus regression tests and usage
  changes to instructions/references. Its apply phase inventories package
  resources, checks for overlapping dirty work, runs focused package tests and
  skill validation, and commits only the approved source files.
- `session-peers`: direct sends now generate correlation IDs, Codex-to-Claude
  sends infer `CODEX_THREAD_ID`, substantial bodies can come from files, and
  unchanged CLI version-drift warnings are rate-limited to once per day while
  `doctor` remains authoritative.
- `agent-team`: trimmed the manifest template's dated illustrative examples in four
  sections to match a downstream resync (uzi's `.claude/agent-team.md`, merged at
  vtmocanu/uzi@d584ea3b), keeping every rule and dropping only the story that
  illustrated it: "Re-derive the claim at the moment you assert it" (the "Twice in
  that run the lead..." example under "Lead's share of this"), "Sweep per FACT
  after the last behavioural commit" (the ten-prose-defect enumeration and the
  three corollary bullets), "An assertion defines its CHANNEL" (the "one place
  cannot drift out of step" passage, "Five files" to "Files"), and "Mutate at the
  CALL SITE, not in the shared helper" (the "already used that instrument on eight
  render sites" example). 360 to 344 lines; rule counts unchanged (12/12, 5/5,
  4/4, 3/3 across the four sections).

### Fixed

- `session-peers`: SIGTERM now defers registry and socket cleanup until the
  polling loop reaches `run()`'s `finally` block. Previously, a signal during an
  in-flight poll iteration could remove the registry record and then let
  `_ensure_record` recreate it after cleanup had marked itself complete,
  leaving a stale Codex peer after the shim exited.
- `session-peers`: Codex thread liveness now works when `CODEX_HOME` is a symlink
  (for example a mackup-managed `~/.codex`). `lsof` reports a holder at the
  symlink-resolved path while the probe paths came from the state DB and
  `CODEX_HOME` unresolved, so every thread read as dead and no shim could start;
  both sides are now canonicalized with `realpath`. `resolve_thread` also honors
  the local registration, so a thread registered by `up <uuid>` still resolves by
  name when a later `/rename` has not yet reached the state DB's `name` column.
  Documented that a continuously-driven Codex thread never idles to drain the
  queue, so a queued message can sit undelivered until the thread goes idle.

## [0.36.0] - 2026-09-03

### Changed
- `agent-team`: two role-body fixes surfaced by CodeRabbit on the downstream uzi sync PR (vtmocanu/uzi#1092), versions bumped so consumers resync. fact-checker (v8 to v9): the "reintroduce the defect" fold runs in a detached throwaway worktree, never in the shared tree, and the original worktree is shown untouched afterwards (the reviewer and auditor bodies already said so). architect (v7 to v8): the write surface is the design-doc directory the `## For this repo` tail names, with `docs/adr/` and `docs/design/` as common examples rather than a fixed list. Regenerated `product-agents/{architect,fact-checker}.md`. SKILL.md Mode 3 Step 4 gains "the lead is a live writer too": hold follow-up commits while a validator reads the tree, or have it read by `git show <sha>:<path>` and name each new tip. `sync.py apply` now also rewrites the `description:` line (library-owned like the body; the same equal-version refusal and `--force` apply), because a library description change could never be synced before and read as MODIFIED drift forever; three tests added.
- `agent-team`: terse generic role bodies. All 14 `prompt_body` blocks in `roles.yaml` were rewritten to keep every rule and drop the discovery stories, dates, retractions and self-reference (98.8 KB → 70.2 KB; per-role −9% to −49%; `skill-reviewer` untouched, it was already terse). Each body was verified by an independent rule inventory of the original against the rewrite (no rule missing, weakened or changed). Versions bumped for the 13 changed roles so downstream consumers resync: coder 12, reviewer 14, auditor 11, tester 12, documenter 5, release 5, spec-keeper 4, fact-checker 8, web-ux 9, tui-ux 2, ux-designer 5, architect 7, researcher 5. Two new generic rules ride the same bump: coder and tester run a gate once to a log and return its status (measured four duplicate gate runs in one uzi run); web-ux treats a browser-CLI launch failure as an environment finding with a three-attempt budget (uzi #1082). `researcher` moves to the sonnet tier (read-only investigation is mechanical; uzi #1080).

- `agent-team`: make regression-test coverage of a bugfix a stated obligation (versions bumped so downstream consumers resync). The mechanics ("prove a regression test goes red", "a test never seen to fail is decoration") were already in the library; the obligation to have one at all was not. tester (v10 to v11): a bug-fixing task is not done until a regression test that fails on the unfixed code and passes with the fix exists, since a green suite is the state the bug shipped under; the sole exemption is a defect with no observable behaviour to assert on, named rather than skipped. reviewer (v11 to v12): a bugfix diff that adds no such test is a Blocking finding, and a test shipped alongside the fix still has to pass the falsifiability check (if it passes on the unfixed code it does not cover the defect). Regenerated `product-agents/{reviewer,tester}.md`.
- `agent-team`: a CodeRabbit-driven reviewer role-body fix (version bumped so downstream consumers resync). reviewer (v12 to v13): deleting the last literal caller of a helper makes it a dead-code candidate, not proof it is dead, since reflection, DI, or a config-driven path can still reach it; the cascading case is held to the same reachability checks the sentence above already requires. Regenerated `product-agents/reviewer.md`. Surfaced on downstream uzi PR #971 (net reviewer range this cycle: v11 to v13).

## [0.35.0] - 2026-08-25

### Added

- `agent-team`: a publish step that emits a tail-free, product-roster set of Claude Code subagent Markdown files under `product-agents/` (one `<role>.md` per role in `roles.yaml`) for a downstream runtime (uzi, PRD #602) to clone at a tag and read into its agent store; uzi runs none of this tooling, it only reads the emitted `.md`. A new generator (`skills/agent-kit/agent-team/scripts/publish_roles.py`, PyYAML) iterates every role dynamically, with a per-role `publish: false` opt-out and no hardcoded role list, so a new role is published with zero generator edits. Each file carries frontmatter (`name`, `version`, `description`, `tools`, `model`, in that order; `version`/`tools`/`model` omitted when empty) plus the generic `prompt_body` with no `## For this repo` tail, matching uzi's frontmatter parser. A new workflow (`.github/workflows/publish-roles.yml`) regenerates on every PR and push to `main` and fails if `product-agents/` has drifted from `roles.yaml` (the "regenerate, then diff" gate shape). Covered by `scripts/test_publish_roles.py`.

### Changed

- `agent-team`: three CodeRabbit-driven generic role-body improvements (versions bumped so downstream consumers resync). auditor (v9 to v10): a missing size or item cap on an external-controlled read is now a finding independently of any wall-clock timeout, since a timeout does not bound body size. reviewer (v10 to v11): "no references" from `git grep` makes a symbol a dead-code CANDIDATE, not proof, so check dynamic dispatch, reflection, DI/plugin registration, generated code, and config-driven entry points before calling it dead. web-ux (v7 to v8) and ux-designer (v3 to v4): guard the `agent-browser session id` capture and abort on an empty value, so a failed session id does not silently fall back to the shared browser tab.
- `agent-team`: backported generic, runtime-agnostic role-body improvements from uzi's product builtins into `roles.yaml`. coder (v9 to v10): prefer the check-mode form of a gate command (`--check`, `-l`, `fmt-check`) over the fixing form so a gate never rewrites files; plus a subagent return-value note (a teammate's final message reaches the orchestrator as its result, so address it as `main`, never a nonexistent `lead`/`orchestrator` agent, which the skill flags as a defect measured downstream). researcher (v3 to v4): the same return-value note. architect (v4 to v5): name the intended durable artifact in the pre-approval summary so the approver gates it. Worker-container and uzi-product specifics were deliberately excluded so the shared library stays neutral.
- Renamed the `skills` skill to `skill-maker`: the old name shadowed Claude Code's built-in `/skills` menu (the enable/disable UI), so `/skills` never reached the authoring skill and a `skillOverrides` entry keyed `"skills"` would have hit the built-in too. `skill-maker` is collision-free and matches the skill's `# Skills authoring` purpose.
- `skill-maker` (formerly `skills`): noted that recent agnix versions deprecate the `target` field, so `agnix --target claude-code` now prints a benign `Field 'target' is deprecated` warning; documented the `.agnix.toml` `tools = ["claude-code"]` config that silences it (there is no `--tools` CLI flag).
- Grouped the ten `prd-*` skills under `skills/agent-kit/prd/`. Because the bundle installs via the `skills/agent-kit` subpath (where npx walks only one level deep), a new `skills/agent-kit/.claude-plugin/plugin.json` registers the `prd/` folder so all eleven skills still install with the same one command. Install names are unchanged (`/prd-create`, `/prds-get`, and so on). New skills dropped into `prd/` auto-join with no manifest edit; adding a brand-new subfolder needs a one-line `plugin.json` entry, which `scripts/check_bundle_coverage.py` now enforces in CI.
- Renamed and expanded the `generate-cicd` skill to `cicd-expert`. It keeps Viktor Farcic's interactive pipeline generator (now `references/generate.md`) and grows into a full CI/CD expert with two modes, generate and advise, plus a progressively-loaded `references/security.md` (supply-chain threat model: SHA-pinned actions after the tj-actions/reviewdog tag-repoint compromise, cache poisoning across the fork/release trust boundary, `pull_request_target` pwn requests, template injection, and the account/repo hardening checklist) and `references/speed.md` (pinned prebuilt tool binaries over compile-from-source, path filters, job DAG, the shared Actions-cache eviction trap, and a repo-local Renovate `customManager` for CI tool versions pinned inline in shell). The name signals the dual role better than the old task-verb name.

### Fixed

- Corrected the vestigial `VERSION` file from `0.24.0` to `0.34.0` to match the latest release tag. Releases run off `v*` tags with auto-generated notes, so nothing reads this file; it had simply drifted.

### Migration

- Re-add under the new name and drop the old one: `npx skills add vtmocanu/skills --skill skill-maker -g -y` then `npx skills remove skills -g -y`.
- `generate-cicd` became `cicd-expert`: `npx skills add vtmocanu/skills --skill cicd-expert -g -y` then `npx skills remove generate-cicd -g -y`. The `/generate-cicd` behavior is unchanged, now reached via `/cicd-expert` (GENERATE mode).

## [0.34.0] - 2026-08-09

### Changed

- Renamed the `agent-permissions` skill back to its original name `claude-permissions`: it manages Claude Code permissions specifically, so the Claude-specific name is accurate. Dropped the brand-substring ban from `scripts/validate_skills.py`, so skill names may now contain `claude`/`anthropic` when the skill is genuinely tied to that product.

### Migration

- Consumers that pinned the old name must re-add and drop it: `npx skills add vtmocanu/skills --skill claude-permissions -g -y` then `npx skills remove agent-permissions -g -y`. If you wired the bundled `dippy-with-auto-fallback.sh` into a hook, repoint it from `~/.claude/skills/agent-permissions/` to `~/.claude/skills/claude-permissions/`.

## [0.33.6] - 2026-08-09

### Changed

- README: made the chooser a heading and reworded "ways" to "options" (`## Two options, pick one`).

## [0.33.5] - 2026-08-09

### Changed

- README: promoted each install path to a top-level heading (`## 🧰 Just agent-kit`, `## 📦 All skills`) and dropped the collapsibles, so each path's auto-update hook shows inline. Shortened the all-skills bundle note to point at the agent-kit table instead of relisting every skill.

### Added

- Credits: noted that the `agent-team` skill's initial design was based on Viktor Farcic's [dot-agent-deck](https://github.com/vfarcic/dot-agent-deck).

## [0.33.4] - 2026-08-09

### Changed

- README: each install path (agent-kit, all skills) is now its own visible section, with the install command and skill table shown outright; only the auto-update hook sits in a collapsible. Skill tables are no longer hidden behind the expander.

## [0.33.3] - 2026-08-09

### Changed

- README: made the install choice impossible to miss. Both one-line install commands (agent-kit vs the full catalog) now show up front, above the collapsibles; each collapsible holds only that path's auto-update hook and skill list.
- README: dropped the `*` vendored markers from the skill tables and their inline legend for readability; the full vendoring attribution stays in Credits.

## [0.33.2] - 2026-08-09

### Changed

- README: reworked into two self-contained collapsible sections (agent-kit-only vs the full catalog), each with its own install command, SessionStart hook, and skill list, over a shared notes block. Trimmed for terseness.

### Fixed

- README: the subset-install example used comma-separated skill names (`-s a,b`); npx `-s` does not split on commas, so it is now space-separated (`-s a b`).

## [0.33.1] - 2026-08-09

### Changed

- README: organized install steps and the skill tables by audience (the `agent-kit` bundle vs the full catalog), and documented two SessionStart hook variants (whole-repo `--skill '*'` vs the `skills/agent-kit` subpath) so bundle-only users get a clear hook.

## [0.33.0] - 2026-08-09

### Changed

- Grouped `agent-team` and the ten `prd-*` skills together under a new `skills/agent-kit/` container so the whole set installs in one command via a subpath: `npx skills add vtmocanu/skills/skills/agent-kit -a claude-code -g -y`. Invocation names are unchanged (they come from frontmatter, not the path). Anything added under `skills/agent-kit/` later joins the bundle automatically. Updated the CI test path, the historical-corpus test's rename-aware roles.yaml walk, the validator docstring, and the README accordingly.

## [0.32.0] - 2026-08-09

### Changed

- `skills`: documented that `npx skills update` (and any `add` without `-a`) reinstalls each changed skill to every *detected* agent (detection is just "the agent's config dir exists") and cannot be scoped, so a SessionStart hook whose every `add` is `-a claude-code` still leaks copies to other agents through the chained `update`; the only fix is to make the other agents undetectable. Added an "Enable / disable an installed skill" section covering the four-state `skillOverrides` control (`on` / `name-only` / `user-invocable-only` / `off`), why `off` beats `permissions.deny: ["Skill(name)"]`, and the name-collision caveat (never install a skill whose `name:` duplicates a built-in such as `claude-api`, or an `off` override would disable the built-in). Noted `npx skills add <source> -l` (list a source without installing, to audit it or spot new upstream skills) and that `--skill` is include-only with no exclude flag.

## [0.31.0] - 2026-08-09

### Added

- `generate-cicd` and `generate-dockerfile` skills, vendored from [vfarcic/dot-ai](https://github.com/vfarcic/dot-ai) `shared-prompts/` (MIT, Copyright (c) 2025 Viktor Farcic). Copied verbatim with the dot-ai `category` frontmatter dropped and a provenance line added. `projectSetup` is a stateful dot-ai MCP tool rather than a prompt, so it cannot be vendored as a standalone skill.

## [0.30.0] - 2026-08-08

### Removed

- `git-worktrees` skill (added in 0.29.0). Its value for the maintainer was marginal once the bare-clone layout was de-emphasized: normal `git worktree add`/`remove` are standard git, and the aliases plus the bare-clone rules already live in the user's gitconfig and global instructions. `prd-worktree` (a concrete PRD action with a bundled script) is unaffected.

## [0.29.0] - 2026-08-08

### Added

- `git-worktrees` skill, migrated from an internal catalog and generalized for public use. Short-lived **normal** worktrees are the default (raw `git worktree add`, or the optional `git new-wt` alias); the **bare-clone-with-child-worktrees** layout is kept as an opt-in advanced section rather than the default. Ships both `git new-wt` and `git clone-wt` as `~/.gitconfig` alias snippets, sanitized of internal URLs, paths, and tool names.

## [0.28.0] - 2026-08-08

### Added

- `prd-worktree` skill, vendored from [vfarcic/dot-ai](https://github.com/vfarcic/dot-ai) `.claude/skills/dot-ai-worktree-prd/` (MIT, Copyright (c) 2025 Viktor Farcic) and renamed from `worktree-prd` to fit the `prd-*` family. Creates a git worktree for PRD work with a descriptive branch name; ships its bundled `create.sh`, referenced via the `<this skill's directory>/…` base-directory idiom so it resolves under npx.
- README: an example installing just the PRD workflow plus the agent team via `-s`.

### Changed

- `prd-full`: updated its cross-reference from `/worktree-prd` to `/prd-worktree`.

## [0.27.0] - 2026-08-08

### Added

- `prd-create`: two uzi options, shown only when the `uzi` CLI or the `uzi-cli` skill is available. **Option 3** commits and pushes the PRD, then seeds it to the uzi factory from a locally-authored plan (`uzi run create --plan-file`) so the worker implements it directly. **Option 4** starts a run and lets uzi plan, then watches for the plan gate (`awaiting_approval`), shows the plan, and approves or rejects it on the user's call.

### Changed

- `prd-start`, `prd-full`: replaced dot-ai's `{{prdNumber}}` / `{{mode}}` prompt templating with Claude Code argument tokens (`$ARGUMENTS`, `$1`, `$2`), so the vendored skills receive invocation arguments under npx / Claude Code.

## [0.26.0] - 2026-08-08

### Added

- `prd-*` PRD-workflow skills (`prd-create`, `prd-start`, `prd-next`, `prd-update-progress`, `prd-update-decisions`, `prd-done`, `prd-full`, `prd-close`, `prds-get`), vendored from [vfarcic/dot-ai](https://github.com/vfarcic/dot-ai) `shared-prompts/` (MIT, Copyright (c) 2025 Viktor Farcic). Copied largely verbatim, converted to the folder `SKILL.md` layout with the dot-ai `category` frontmatter dropped and a provenance line added to each. See the README Credits section for attribution.

### Changed

- `skills`: document that an unquoted `: ` (colon-space) in a frontmatter `description` makes the `npx skills` YAML parser silently skip the skill (`mapping values are not allowed here`); reword or double-quote the description.
- README: lead with the `npx skills` install flow (all skills, a specific subset via `-s`, and the auto-update `SessionStart` hook), and move the dot-ai path into a collapsed Legacy section.

## [0.25.0] - 2026-08-08

### Changed

- `reflect`, `done`, `upgrade-advisor`: converted from flat `<name>.md` files to `<name>/SKILL.md` folders so the `npx skills` package manager discovers them (npx reads only folder skills; dot-ai continues to accept both forms).
- `agent-team`: normalized bundled-file references (`roles.yaml`, `manifest-template.md`, `scripts/sync.py`, `scripts/test_sync.py`) from bare-relative paths to the `<this skill's directory>/...` base-directory idiom, so they resolve when the skill is installed via `npx skills`, which copies each skill folder verbatim with the working directory set to the consumer repo rather than the skill directory.
- Migrated the skills' source-of-truth and regeneration notes from the dot-ai pipeline (`dot-ai skills generate`, `/dot-ai-skills`, `~/.claude/commands/`) to the `npx skills` model (`npx skills update`, `~/.claude/skills/`), matching the move of this catalog onto the npx package manager (`agent-team`, `agent-permissions`, `done`, `upgrade-advisor`).

### Removed

- Retired the `cmux` skill family (`cmux`, `cmux-browser`, `cmux-customization`, `cmux-diagnostics`, `cmux-keyboard-shortcuts`, `cmux-markdown`, `cmux-settings`, `cmux-workspace`) into `retired/`. They are no longer discovered as active skills; see `retired/README.md`.

### Fixed

- `done`: the frontmatter `description` contained an unquoted `: ` (colon-space), which the `npx skills` YAML parser rejects ("mapping values are not allowed here"), so npx silently skipped the skill while dot-ai's more lenient parser had accepted it. Reworded to remove the colon-space, and updated the invocation hint from `/dot-ai-done` to `/done`.

## [0.24.0] - 2026-08-08

### Added

- `agent-team`: new **skill-reviewer** role (v1). Reviews an added or changed skill (`<name>/SKILL.md` plus supporting files) against skill-authoring best-practices and the repo's linter, read-only, reporting findings by severity. Auto-picked when a repo is a skill catalog (`triggers_on: **/SKILL.md`); wired into Step 2 role-picking and Step 3 tail guidance.

## [0.23.0] - 2026-08-08

### Added

- `skills`: new skill for authoring, linting, and publishing Claude Code skills with the `npx skills` package manager. Covers the edit-source-not-installed-copy rule (owner vs consumer paths), folder `SKILL.md` layout and base-directory references, frontmatter and description limits, design principles, the `$1`/`$2` code-block substitution gotcha, agnix linting, and the add/update/remove scopes plus lockfile locations.

## [0.22.0] - 2026-08-07

### Added

- `agent-team`: **architect (v4)** gains a re-checkable-PRD-claims block (cite files by path plus a searchable symbol rather than a line number alone, mark "file X already exists" as verified at authoring time, and show the exhaustive search behind any "field read nowhere else" claim), a milestone-gating self-check (a milestone that "lands this run" must not depend on a gate that is itself deferred), and a capability probe before writing gated-contingency prose. It also absorbs the **pre-approval discipline** promoted up from the uzi product builtins: write the durable ADR or design doc only once the decision is taken, never before the plan is approved.
- `agent-team`: **fact-checker (v7)** gains two verification techniques. Mutation-test a regression test at the call site (reintroduce the defect, confirm the new test reddens for the stated reason, then restore the tree and show it clean), and verify an external standard, spec, or normative citation against its **source text** rather than the document that cites it (recomputing any claimed number from raw inputs). Plus a note to delete scratch artifacts fetched outside the worktree.
- `agent-team`: the lead now escalates an **unsatisfiable acceptance criterion** to the user before authoring a full multi-milestone plan, rather than burying the deviation inside the plan and submitting it (SKILL.md, Step 2).

## [0.21.0] - 2026-08-06

### Added

- `agent-team`: **`scripts/sync.py`, the only executable this skill currently ships.** The load-time staleness pass is prescribed as mandatory and compares the generic BODY as well as the `version:`, because `roles.yaml` allows one bump per release rather than one per edit, so a body change can ship without an increment and is invisible to a version-keyed comparison by construction. That check had no tooling, so every session either re-derived an 11-file body comparison by hand or wrote a throwaway to do it. `check` classifies each file as `ok` / `STALE` / `MODIFIED` (equal version, content differs) / `CUSTOM` / `LEGACY` / `BAD-FM` / `ERROR`, and `apply` performs the Mode 2 Step 5 merge: generic body replaced from the library, `version:` rewritten, `## For this repo` tail preserved byte-exact — verified by re-reading the file and comparing BYTES, which is what makes the claim survive a CRLF input. Exit codes separate a finding (1) from the instrument failing (2), so an unreadable library cannot be read as drift that was never measured. Every apply that replaces a body writes a `.pre-sync` backup beside the file and names it on stdout.
- `agent-team`: **`apply` refuses rather than overwriting** a role with no library entry, a role whose name would resolve outside the agents directory, a symlinked agent file, a frontmatter a strict parser rejects, a body that differs at EQUAL version (the axis-3 local modification; `--force`). A body carrying lines the library lacks is DROPPED with a warning rather than refused (see below). The last is about the body and not about whether the file has a tail: a file whose body is purely a stale copy has nothing to preserve and syncs normally, tail or no tail. Every guard runs over every named role before the first byte is written, so a guard refusal never leaves a partial batch.
- `agent-team`: **an unparseable frontmatter is now a reported status (`BAD-FM`), not a crash and not an `ok`.** Claude Code's loader tolerates an unquoted `description` containing `: `, which is illegal YAML; a stricter downstream parser rejects it, so the copy that works in use is the one hiding the defect. The script recovers what it can by regex, reports the parse error, and suppresses the `description`/`tools`/`model` verdicts it can no longer derive rather than emitting confident findings ("tools differ, file 0") produced by its own failed read.
- `agent-team`: **`scripts/test_sync.py`, 45 stdlib-`unittest` regressions**, most pinning a defect review found in a draft of `sync.py`. Both validators independently promoted "462 lines of new executable with zero automated coverage" as the mechanism that would let the next regression ship, and they were right within the hour: the suite caught two defects introduced by the fixes themselves (`BAD-FM` outranked by `STALE`, so the row said "run apply" for a file `apply` refuses; and disabling newline translation broke frontmatter detection on CRLF files outright), then a third that only a realistic fixture could reach.

- `agent-team`: **`test_sync.py` gains four INVARIANTS and a HISTORICAL CORPUS** (62 tests). Every other test in the file pins a known defect, which means every fixture was authored by someone who already knew what they were looking for — the failure mode the file exists because of, since two independent reviewers and the author all built append-shaped fixtures for a defect that only appears in replace-shaped input. The invariants (apply is idempotent; check is clean after apply; the tail is byte-identical across apply; apply on an already-current file is a byte no-op) come from the contract rather than from anyone's model of the input. The corpus generates a roster from each of the last eight `roles.yaml` revisions and asserts it syncs with the tail intact — real inputs, no imagination, and the instrument that produced every finding in this review that no authored fixture reached. Both are mutation-checked: reverting the `adds` predicate, the tail preservation, or idempotence reddens them.

- `upgrade-advisor`: **new "bundled alerting rule / health check" change class, a Step-7 measured example, and a Trap** — an upgrade whose payload includes default-on alert rules (or repairs a dead one) must have each rule dry-run against live signal *during* the eval. A rule that was absent or dead fires the instant it activates on a pre-existing latent condition, so a "safe bump that adds monitoring" is not automatically a quiet one. The worked example is the certmon `4.1.0 → 4.2.0` bump: 18 alerts fired on `broken_symlink`/`out_of_scope_symlink` errors that had been emitted continuously on 4.1.0 too — the old `X509ExporterReadErrors` alert was simply dead (renamed metric), so nothing had ever paged, and the eval waved the new alerts through as "net positive, minimal fatigue."

### Fixed

Everything below was found by review of the first draft, before merge. Each has a named test.

- **`--agents`/`--library` before the subcommand were accepted and silently discarded.** `parents=[common]` on a subparser re-applies its own default over the value given earlier, so `--agents X apply role` wrote to `./.claude/agents` — a tree the operator never named — destroyed a repo-owned line there, left X untouched, and exited 0. `--library <broken> check` reported the roster CLEAN. Fixed with `argparse.SUPPRESS` on the subparser copies. The defect was introduced by the fix for a usage error, and traded a loud failure for a silent wrong-target write.
- **`apply` destroyed inline hand-tuning in any file that HAD a tail.** The guard was gated on `agent.tail is None`, so two files identical but for a tail got opposite treatment: the tail-less one refused, the other silently rewritten. `body_delta`'s own docstring stated the principle unconditionally; only the code was conditional. The guard is now about the body and `--force-inline` is a separate flag from `--force`, so deciding the equal-version question for one role no longer disarms the content-destroying guard for the others.
- **A non-integer `version:` produced a duplicate YAML key and never converged.** `version: "1"` missed the `^version: *\d+ *$` replace, fell through to the insertion path meant for pre-versioning files, and PyYAML's last-wins resolution then kept the OLD value. Three `apply` rounds reported `version -> 2` and left the file reading 1 each time. The post-write verification checked the tail and the body and never the version — the one thing that branch exists to write.
- **The tail was not preserved byte-exact on CRLF input, and the verification was built so as not to see it.** `read_text`/`write_text` normalize newlines, and the check compared two already-normalized strings. Files are now read and written with translation off, the comparison is on bytes, the synced body is emitted in the file's own convention, and comparisons are newline-agnostic so a CRLF file does not read as having replaced its whole body.
- **A library-supplied role name could write outside the agents directory** (`name: ../CLAUDE-notes`); membership in the library was doing duty as a path check. Targets are now resolved and required to sit directly in the agents directory, and symlinked agent files are refused rather than written through.
- **The write was non-atomic** — `mode="w"` truncates first, so a failure partway through left half a role prompt with the tail gone. Now a sibling temp file plus `os.replace`.
- **`body_delta` miscounted any line beginning `++` or `--`,** because it filtered unified-diff headers by prefix. The library's own auditor and reviewer bodies each carry a line starting `--oneline -3`, so the deltas this skill reported for them were 28 when the truth was 29; worse, a repo-only line beginning `++` could drive `adds` to zero and disarm the inline-tuning guard entirely. Counted from `SequenceMatcher` opcodes now.
- **One malformed file aborted the whole roster scan**, printing zero rows with an exit code meaning "drift found". Per-file errors are now an `ERROR` row; the other rows still print, and the run exits 2 because for that file nothing was measured.
- **Exit-code contract violations:** an empty agents directory, a malformed library entry, `roles:` as a mapping, and a non-UTF-8 agent file all exited 1 (drift) rather than 2 (instrument failure). `apply` could also return 1 — documented as "nothing applied" — after writing files; the version stamp now runs in the guard phase, so a guard refusal never leaves a partial batch; a write error returns 2 with the file named.
- **Three rounds of review moved one threshold and broke the untested side of it each time, so the guard is gone and an unconditional UNDO replaces it.** Round 1 gated the refusal on the file having no tail, so two files identical but for a tail got opposite treatment. Round 2 de-gated it, and counting a `replace` opcode toward "lines the library lacks" made every library REWORDING look like repo content: refusing fired on 17 of 51 real library edits in this repo's history (18 of 52 if the commit that introduced per-role versioning is counted; this figure excludes it) and on **11 of 11 roles** for the bump that fixed an unreachable report recipient, which is the release this skill cites as motivating the body diff. Round 3 counted `insert` only — and that is blind to a human EDITING a library line in place, because it produces the same `replace` opcode as the library rewording it. Measured over every historical `roles.yaml` revision: of 119 (role, release) pairs whose body differs, the insert-only warning fired on **zero**, while 99 carried a `replace` that would have been dropped in silence. A compensating control with a measured firing rate of zero on real data is not a control.

  No predicate can separate "the library reworded this" from "a human edited this" — the opcodes are identical. So `apply` now writes a `.pre-sync` backup whenever it replaces a body at all, names it on stdout beside that role's success line, and says so in the closing message. There is deliberately no distinct exit status: once the predicate was corrected the condition fires on every ordinary sync, and a nonzero status meaning "it worked" is worse than no signal. The one guard that remains is the equal-version refusal, where the difference is genuinely unexplained.
- **`apply` now writes a `.pre-sync` backup, names the drop on stdout, and exits 3 — because the recovery instruction it gave was false in ordinary repo states.** The warning said to check `git diff`. With the roster committed and the hand-tuning added since, `git diff` shows exactly one deletion, the version line, which is the signature the drop-free closing message calls the all-clear: the prescribed check returns "clean" in the one case where content was destroyed permanently. Measured unrecoverable from git in 2 of 3 ordinary states, including "the roster was generated by `init` and not yet committed", which every consumer passes through. Separately, eleven files could each lose a repo-specific line while every stdout line read `preserved` and the status read 0, so the machine-readable channel could not distinguish the outcomes at all. A backup asks the operator for no decision, which is the property that made refusing fail.
- **The atomic-write fix had silently removed a protection:** `open(path, "w")` needs write permission on the FILE and `os.replace` only on the DIRECTORY, so a `chmod -w` file that used to be refused was being overwritten and its mode widened to 0644. `apply` now refuses an unwritable target, and the temp file carries the original's mode across the replace. The temp name comes from `mkstemp` rather than the target's name, so two agents applying the same role in one repo cannot truncate each other.
- **`cmd_diff` never got the path containment `cmd_apply` did** — a hostile `--library` declaring `name: ../PRIVATE-NOTES` made `diff` read and PRINT a file outside the agents directory, which for an agent is a disclosure into its context and its report.
- **The `is_symlink` guard was dead code** (`Path.resolve()` follows symlinks, so it never fired) and the case it missed — a symlink pointing INSIDE the agents directory — rewrote another role's file under the requested role's name. Tested on the unresolved path now.
- **`stamp_version` stripped the CR from the version line on CRLF files**, the same class as the defect it was written beside, and invisible to all three post-write checks because none of them compares frontmatter bytes. `agent.newline` is also derived from the first line terminator rather than from "a CRLF appears anywhere", so a stray CRLF in the tail no longer converts the whole body.
- **A library value that is present but null or wrong-typed** (an emptied block scalar, an ordinary `roles.yaml` slip) crashed with exit 1 — "drift found" for an unreadable library. Types are validated next to the presence check. Console output is also pinned to UTF-8, since a C locale made printing a row raise and exit 1.
- **"exit 1 always means the tree is untouched" was too strong.** The guard-phase claim holds, but an uncaught `OSError` mid-batch is also exit 1, because that is Python's code for a traceback. Write errors are caught and returned as 2 with the file named, and the docstring no longer says "always".
- **Smaller:** `apply` no longer proceeds on a `BAD-FM` file whose frontmatter a strict parser rejects; `MISSING COORDINATION TOOLS` is drift even when the file matches a library that is also missing them; a `CUSTOM` file no longer holds the mandatory load-time check permanently red; `diff` and `apply` agree on an unknown role; the tail marker is matched as a heading line with an optional suffix (`## For this repo (uzi)`), which an exact match had reported as tail-less across 10 of 11 files in a live roster; and the "not compared" note names the actual parse error instead of saying "unparseable" about a file with no frontmatter at all.

## [0.20.0] - 2026-08-04

Covers three streams that had accumulated on `main` since 0.19.0: the 9-role reflect pass, the per-agent context-budget work, and a new reflect pass from a 6-milestone, 11-role run. Most role bodies moved, so a consumer regenerating from this release should expect `/agent-team update` to report its roster stale. Net `version:` deltas from 0.19.0: coder 5 to 6, reviewer 5 to 7, auditor 5 to 7, tester 6 to 8, documenter 3 to 4, fact-checker 5 to 6, spec-keeper 2 to 3.

### Added

- `agent-team`: **a gate slot now records the ENVIRONMENT it runs in**, read off the CI job's image plus what is absent there, and the `tester` states the environment behind every figure it reports. Where CI runs the same command in a different image the tester runs it there too and diffs the test NAME SETS rather than the counts. A suite-level skip never registers its inner tests at all, so the count does not drop, it becomes a different count: one run had 86 tests that were never registered in CI while every local run showed them green, and no gate went red. A repo with no way to enumerate what ran is now reported as a gap, because an unenumerable gate cannot be diffed.
- `agent-team`: **the pre-release summary must list the values this change writes into a live system that no gate can check**: usernames, service accounts, endpoints, ports, secret key names. The literal strings, with the file and the system each addresses. This class is invisible to the entire gate by construction, since the repo holds no instrument that can reach the system a value refers to, and the user is the only cheap one. The matching `fact-checker` rule treats a config value destined for a deployment artifact as a claim about a live system and reports it UNVERIFIABLE with the operator check named, rather than skipping it as configuration. Motivating case: a service account copied from a spec's illustrative example passed six milestones and a validator wave green, then returned HTTP 401 on the first live call. The account was real and belonged to a different system.
- `agent-team`: **crossings are now recorded in the brief** (`crossed: <role> — <item> — recovered by standalone re-send`) and a send is gated on having seen the worker's idle notification, a property of the recipient, rather than only on the message carrying one item, a property of the payload. The one-item rule was justified by six sessions of measurement, but nothing writes crossings down, so the evidence could only ever accumulate what someone happened to remember: one run produced 2216 lines of log and zero crossing records, equally consistent with the rule working and with crossings going unlogged. Every recorded recovery names an idle worker; the item count came along for the ride.
- `agent-team`: **a retirement sweep is two passes** in both `documenter` and `spec-keeper`. Pass 1 finds the token, pass 2 opens every hit and asks whether the sentence is still true. Output is a per-site verdict (`updated` / `correct as history` / `already accurate`), never a count, because a count reads identically whether pass 2 happened or not. A carried-forward item names the fact that changed rather than the token, since "sweep for `OLD_VAR`" survives its own completion: the grep comes back empty, the item is ticked, and every sentence that assumed the old behaviour without naming it stands untouched.

- `agent-team`: Mode 1 Step 1 **measures the root `CLAUDE.md` and reports the number**. It is loaded in full every session and a subagent is its own session, so the file is paid per teammate spawned and occupies that share of every teammate's window. Past the documented under-200-lines bar, Step 1 proposes a split into path-scoped `.claude/rules/*.md` as one more item in the Step 4 proposal. Measured 2026-08-04 on a four-toolchain repo: 578 lines / 124,514 bytes became 186 / 40,453, so an eight-agent wave stopped carrying about 170k tokens of startup preamble. `Explore` and `Plan` are documented exceptions that skip `CLAUDE.md` entirely.
- `agent-team`: the same step requires the move be **proven byte-exact by reassembly diff**, and warns that fidelity is the easy half: byte-exact extraction silently falsifies every sentence describing POSITION ("below", "above", "this file", "stated in four places"), plus inbound references naming a deleted heading. Measured on that repo, zero content lost and 26 sentences made false, 14 in one workflow document nobody swept. It also records why a rule whose failure is irreversible must stay in the root: a path-scoped rule fires on a file READ, so it arrives after the decision to act.
- `agent-team`: Step 1 gains a **dead-weight and too-large-to-read probe**, with an executable threshold (roughly 10% of the smallest context window on the team) rather than a judgement.
- `agent-team`: Mode 3 Step 4 gains **paste the pointers you already found, labelled `exhaustive` or `starting point`**. Validators cold-start, so N of them re-derive one search. The label is the check that makes it a step rather than a caution, and it guards the real hazard: the SET of locations is itself a claim, so naming four files when the defect is in a fifth makes every validator inherit the omission at once.

### Changed

- `agent-team`: **a dispatch PASTES the tree evidence instead of stating it.** Mode 3 Step 4 previously asked the lead to say whether a writer was live in the pinned worktree; it now requires the pasted output of `git -C <worktree> status --short`, `git -C <worktree> log --oneline -3` and `git worktree list`. Producing that output is the check, whereas writing the sentence is compatible with never having looked, and the two cost the same. `reviewer` and `auditor` carry the receiving half: a dispatch must open with that evidence, and where it is absent the validator derives it and reports that it was missing. Enforcement sits in the role bodies because the lead has no role file and nothing else constrains what it asserts. One run produced six wrong lead claims about tree and commit state, four of them exactly this paste, including a worktree described as clean while a writer was live in it and a `git reset --hard` run in a worktree with an assigned writer.
- `agent-team`: **a carried-forward finding is re-derived at the new SHA starting with the LOW ones** (`reviewer`, `auditor`). Severity ranks consequence-if-true, not chance-still-true, so working top-down re-derives the items least likely to have been fixed while the ones a coder swatted in passing keep riding along.
- `agent-team`: **on validator disagreement, each gets the other's demonstration and owes a measurement back, not a position**, folded into Step 4's existing synthesize step. A ruling that adopts neither is a normal outcome: two validators can both measure correctly and disagree because they measured different things. Adjudicating from the two reports alone reduces to trusting whichever is written more confidently.
- `agent-team`: **a worklist item quotes the finding's demonstration and names its author**, with the lead's paraphrase on a separate labelled line. Collapsed into one sentence, the worker cannot separate what was measured from what was inferred, and a paraphrase silently upgrades: "this may not hold when X" becomes "this is broken", the coder fixes the lead's version, and the original finding is never addressed.
- `agent-team`: **parallel implementers are named per UNIT** (`coder-m2`), not per role. The `-N` collision suffix encodes spawn order and nothing else, while a unit name makes roster line, worktree, branch and merge target one identity, and survives a recycle.
- `agent-team`: Mode 4 reflect item 7 sources the implementation-task count from the brief rather than `TaskList`. The task list is documented-volatile and reflect runs at the very end, which is when it has been observed empty; a `TaskList` returning nothing yields "0 implementation tasks", a false measurement rather than a missing one.

- `agent-team`: **the recycle rules no longer depend on a number nobody can read.** Both the "Mandatory pre-dispatch check" (`>30%`) and the force-recycle (`>85%`) gated on a teammate's context budget, which the same section already said has no native readout. Verified against the docs 2026-08-04: there is no live readout, which is a conclusion drawn from the absence of any documented live-query path rather than a quotation (an earlier draft of this entry carried a quote attributed to the monitoring docs that appears nowhere in them; it was a fetch tool's summary mistaken for its source); `TaskGet`/`TaskList` expose no token fields and `TaskOutput` is deprecated and steers you away from a local agent's `.output` (the SKILL.md text quotes it); and OpenTelemetry cannot even separate teammates, since `agent.name` replaces user-defined names with `custom` and every agent-team role is user-defined. A percentage is also model-relative, because a subagent's window is sized by its own model. The pre-dispatch check now counts tasks dispatched since spawn, which the lead has in its own record, and the force-recycle now triggers on a `compact_boundary` in the teammate's transcript, which is the harness stating the fact rather than the lead estimating it. Recorded honestly: the count is a proxy and will misjudge a teammate whose single task was enormous, but it replaces a check nobody could perform at all.
- `agent-team`: the same section records that **subagents auto-compact**, so a teammate does not fall off a cliff at a threshold; it compacts and continues. Recycling is therefore about the relevance of carried context, not about rescuing a session from overflow, which is a weaker and more accurate rationale than the one the `>85%` rule stated.

### Previously unreleased: the 9-role reflect pass (landed on `main` after 0.19.0)

- `agent-team`: `coder` v5 to v6. A "because" clause is a claim about code you have not run: either run the mechanism and report the result, or cut the clause. Adds the copy-sweep, since a correction is not finished while its duplicates stand. The rule already existed in `reviewer`, `auditor` and `fact-checker`, three readers, and was absent from the only role that writes comments.
- `agent-team`: `reviewer` and `auditor` v5 to v6. Build only from a tree you control at a known SHA, even when you write nothing, and re-run the whole batch on finding one contaminated result. Of four agents on one branch, only the one whose body carried this rule complied; the other three each measured a mid-edit tree.
- `agent-team`: `reviewer`, `auditor` and `tester` gain the owned-responder control. When the instrument is a server or socket another process could own, the control must prove the responder is yours: a failed bind plus a stale listener returns a uniform clean result across every cell, which reads exactly like the whole class being rejected by the guard.
- `agent-team`: Step 1 gains a fetch before recording the branch point (one brief asserted a base that was four merges stale, costing 48 minutes of re-validation); Step 3's design wave gains the fact-checker, with why a citation pass cannot substitute for it; and the on-load staleness pass now diffs bodies rather than version numbers alone, after a version-only check reported all-clear on a tree where 9 of 11 bodies had drifted.

## [0.19.0] - 2026-08-03

Workflow-only. **No role body changed and no role `version:` moved**, so a consumer regenerating from this release will NOT see its roster reported stale: `/agent-team update` stays quiet and the change is in how the lead drives the team, not in what the teammates are told.

### Added

- `agent-team`: Mode 3 Step 4 now covers dispatching a validator at an **uncommitted working tree**, which the neighbouring "pin review scope to explicit commit SHAs" rule silently did not. There is no SHA to pin, so the validator checks a tree the author is still editing and its findings land against a state that no longer exists. Snapshot first (`git stash create` yields a throwaway commit object without touching the tree), dispatch at the snapshot, and name it in the prompt. The cost is paid twice: findings cannot be sorted into live-versus-already-fixed, and the validator loses the ability to claim independence, since a fact-checker that re-derives a mechanism before reading your assertion has corroborated you while one that reads it first can only agree. Which of those you get becomes an accident of timing rather than a property of the check. Validated 2026-08-03 on a PRD edit rewritten twice under two running validators: the fact-checker had to segregate its verdicts into EARLY (correct at the state it read, target since deleted) versus current, and observed that its strongest finding "only counts as corroboration because I happened to reach it before the file changed under me".
- Repository: `.github/CONTRIBUTING.md` documents this repo's own `prds/` convention (naming, required sections, milestone-checkbox discipline), which no document described. Note that adding `prds/` matches the `agent-team` `architect` role's `triggers_on`, so a team generated for this repository now selects an architect.

### Changed

- `agent-team`: **Mode 3 Step 2's task graph now follows the decomposition instead of hardcoding one implementation task.** The graph the lead builds was serial, and it disagreed with `roles.yaml`'s parallel coder contract, with Step 3's "Parallel same-repo waves" section, and with Step 4's pipelining rule 116 lines further down. A task graph is executed rather than read, so the serial one won. Implementation is now one task per file-disjoint unit, each validator task blocks on its own unit rather than on all implementation, and a multi-unit run adds an integrated pass over the combined diff. A single-unit task produces exactly the previous graph with no extra decision, and the split rules are referenced in `roles.yaml` and Steps 3 and 4 rather than copied into Step 2. The lead states the unit split as one line in the brief's `## Roster` section.
- `agent-team`: **Mode 4 reflect now returns concurrency and wall-clock numbers** (item 7), read from the brief's roster lines and `git log` on the work branch, with every figure labelled measured or recalled. Reflect already produced dated session observations; it produced no timing data at all, so no workflow change to the team's parallelism could be compared against anything.
- `agent-team`: `manifest-template.md`'s default flow matches the new graph and points at Mode 3 Step 2 as authoritative rather than restating it. The release steps and their user-confirmation gate are unchanged.
- `agent-team`: **only the read-only wave may overlap the lead's integration gate**, never a second implementation unit, and the contention cost is now counted against the gate rather than only against the clock. A sibling project running this same fan-out shape measured one suite at 36.1s to 79.8s on a constant test tally, and 33.8s to 89.6s on another, pushing into timeouts that had already been raised because of contention. A gate that reddens intermittently is weaker verification than a slow one, because the documented human response is to re-run and the retry destroys the evidence. Mode 4 reflect item 7 gains a gate-flakiness figure so a run that got faster while acquiring a flaky gate cannot read as an improvement.

## [0.18.0] - 2026-08-03

Seventeen commits had accumulated on `main` since 0.17.0 without a release, so this entry covers the whole backlog. Every role body moved; a consumer regenerating from this release should expect an `/agent-team update` to report most of its roster stale.

Note on version numbers: `roles.yaml` states one bump per release, not one per edit. Because these landed as seventeen separate commits directly on `main` with no release between them, several roles incremented four or five times for what a consumer sees as one body change. The numbers below are the net delta from 0.17.0. They are not renumbered: a downstream file already stamped at the higher number would otherwise read as ahead of the library.

### Added

- `agent-team`: **`manifest-template.md`**, a new sibling file holding the workflow-doc template that init copies into a repo's `.claude/agent-team.md`. It was inline in `SKILL.md`, which made that file a third longer for readers who never execute the template. The template also gained five verification sections earned on one batch that shipped six code defects and ten prose ones, where every prose defect was a true statement a neighbouring commit falsified and none had an executable control: sweep per fact after the last behavioural commit; two negative results from instruments that share an assumption are one negative result; an assertion defines its channel; mutate at the call site, not in the shared helper; and typecheck the mutated tree before reading the test result.
- `agent-team`: **quality-gate discovery** across eight slots (format, lint, typecheck, test, dead code, coverage, security scan, pre-commit), mining CI job definitions rather than trusting a root config nothing invokes. Commands are recorded in check mode only, with a `(rewrites files)` suffix where no check variant exists, and task-runner targets are opened and read because a fixing flag hides inside them. A slot with no check is the literal `none (gap)` rather than an omission. The workflow doc's single "Lint command" line becomes a `Quality gates` block the lead pastes into every validator dispatch. Before this, lint was mentioned three times in 648 lines, all inside the coder, and had exactly one self-reporting owner and no verifier.
- `agent-team`: a **design-critique wave before the implementer spawns** (Mode 3 Steps 2 and 3). Reviewer, auditor and architect get the brief alone and must, for every mechanism it asserts, name the file that implements it and quote the line. The design freezes when the coder spawns; a later design change is a new wave, not a message. The tester now spawns after the coder's first commit rather than at kickoff, so its harness is built against a tree that is not moving.
- `agent-team`: **Mode 4 reflect now covers `SKILL.md`**, not only `roles.yaml`. The largest cost in the run that motivated it was a step in the wrong order, which no role-body edit could fix.
- `agent-permissions`: a **kill switch**. `touch ~/.dippy/OFF` bypasses dippy entirely, per invocation, with no restart: the wrapper emits no decision and the host's own permission handling takes over. `rm ~/.dippy/OFF` re-enables.

### Changed

- `agent-team`: **every role body moved.** Net version deltas from 0.17.0: coder 1 to 5, reviewer 1 to 5, auditor 1 to 5, fact-checker 1 to 5, tester 2 to 6, documenter 1 to 3, release 1 to 3, web-ux 1 to 3, architect 2 to 3, researcher 1 to 2, spec-keeper 1 to 2. The load-bearing ones: all dispatched roles now treat an instruction that quotes a file or says a fix "did not land" as a claim about a tree that has been changing, and open the file at HEAD before acting; the tester learns that a green suite is not evidence a property is pinned, that a fold is a write and belongs in a detached worktree, and that presence checks are monotone under insertion; reviewer, auditor and fact-checker require a demonstration before Blocking or REFUTED, with sub-bar items in a mandatory separate list; the coder stages and commits by explicit path and never `git add -A`; and the releaser learns that a release may extend past the tag into a GitOps deploy, and that it is stateful across delegations.
- `agent-team`: **Mode 3 Step 4 gains a dispatch invariant: one actionable item per message.** Mailboxes are read between turns, so delivery races a turn boundary and the loss is per item; N items are N independent chances with no observable difference between partial and full absorption. Six sessions of prose about crossing had not moved the number. The brief becomes the spec: corrections amend it and messages only name the section that moved.
- `agent-team`: **the lead does not author the control for its own claim.** Naming a fold class in the brief makes three validators one instrument, and an acceptance criterion written by the party being tested can demand a red its own fix makes impossible. Both happened in one session.
- `agent-team`: the **severity-bar trigger becomes a command rather than a judgement.** `git diff --numstat` the deliverable between findings rounds; if executable content did not move, the round produced no behavioural change and blocking now requires a demonstration.
- `agent-team`: **ref-moving commands are never the lead's in a worktree with a live writer**, and a push publishes the SHA that was gated rather than the branch that points at it (`git push origin <sha>:refs/heads/<branch>`). A branch name resolves at push time; a gate result is bound to a SHA.
- `agent-team`: **verify the reported SHA, never `HEAD`**, plus the early-versus-stale distinction for a probe that disagrees with a report. Never instruct a worker to edit a script that is currently executing, and treat a refusal as correct.
- `agent-team`: **Mode 2 detects local modification at equal version, and custom roles absent from the library**, neither of which a version comparison sees. Every such row now carries a backport verdict (keep local, or propose for `roles.yaml`) with a reason: library to repo was fully specified, repo to library had no mechanism at all.
- `agent-team`: **Mode 3 Step 1 decides where the brief lives, in the precheck**, preferring a tracked path outside an ignored directory. Step 2 says how to close a skipped task, since `TaskUpdate` has no "closed with a reason" state, and writes the roster sweep into the durable brief as well as the task list, which a recorded session found empty at cleanup.
- `agent-team`: **every `SendMessage` instruction now names `main`.** The bodies said "report via SendMessage to the team lead" at 18 sites and never named a reachable address, so the model picked one; a downstream vendor measured 18 working against 8 failing across three real runs.
- `agent-team`: `SKILL.md` net 631 to 727 lines despite the template moving out to its own file.
- `agent-permissions`: the auto-mode filter now applies only to `PreToolUse` verdicts. `PostToolUse` afterthoughts are plain text rather than JSON, so the filter was swallowing them; non-`PreToolUse` events pass through untouched.

### Fixed

- `agent-team`: the `release` role's `triggers_on` had no GitLab pattern, so a repo whose only release signal is a tag-gated `.gitlab-ci.yml` never matched and the role was silently left out of the roster at init. Added `.gitlab-ci.yml` and `.gitlab/**` alongside the existing Forgejo and GitHub workflow globs. Found on a repo that publishes images, a Helm chart and a CLI on `$CI_COMMIT_TAG`, documents the full tag-then-bump-`targetRevision` GitOps procedure, and still had no releaser: exactly the two-step flow the role's body was written for. No `version:` bump, because `triggers_on` is read fresh from the library at init/update and is never stamped into a generated `.claude/agents/<role>.md`; bumping would flag every existing `release.md` as stale for a no-op body replacement.
- `agent-team`: a `--repo` regenerate reports success over a no-op unless the cache is refreshed. `dot-ai skills generate --repo <url>` rewrites every generated file from the server's cached clone: fresh mtimes, `Skills generated successfully`, exit 0, and the old content. Mode 4 now says to run `dot-ai prompts refresh` first and to verify by content, since a success line cannot distinguish a fresh render from a cached one.
- `agent-team`: fixed self-contradicting watcher guidance. The "validated watcher shape" recommended `pgrep -f <script>`, a pattern match the same file warns against; a harness that re-execs under `env -i` drops the path prefix and makes such a watcher fire a phantom "finished". Now watches by identity (`kill -0 <pid>`).
- `agent-permissions`: documented why path rules silently never fire in dippy v0.2.7. Pattern tokens align with command tokens, so `ask rm /*.git/*` matches `rm <path>` but not `rm -rf <path>`, which needs a `-*` slot; and a pattern token containing a slash is matched against a single argument and must be absolute, so `*.git/*` can never fire while `/*.git/*` matches at any depth. Also records that `set default deny` is not valid syntax and that an unparseable or missing config falls back to the global file in silence.
- `agent-permissions`: kill-switch documentation now points at `scripts/dippy-toggle.sh`, which also flags the case where `settings.json` stopped routing hooks through the wrapper, making the `OFF` marker inert.

## [0.17.0] - 2026-07-20

### Changed

- `agent-team`: **tester role gains `Edit, Write`** (version 1 to 2). The tester body already prescribes test-authoring ("add tests that exercise the new behavior", "write a new test", "Commit a deliberately-failing test on its own"), and its "read-only by default" clause forbids only *external* mutations (push, merge, PR comments, workflow_dispatch), not local file writes; but the tool allowlist omitted `Edit, Write`, so the tester could only author via Bash heredocs, against the allowlist's intent. Added the tools so the tester authors RED tests as the body already describes. Surfaced on a PRD run where authoring an e2e test leg had to be routed to a coder because the read-only tester could not write files.
- `agent-team`: **architect gains a seam-completeness review lens** (version 1 to 2). Section C (PRD writing/review) now requires: when a milestone is a SEAM that later milestones consume (for example "this pre-lands the interface that makes M2 and M3 file-disjoint"), specify EVERY field, prop, and interface member each downstream milestone will read from it; an incomplete seam is not "done", it leaks work back as authorized edits into a supposedly-frozen file. Motivated by a run where a seam milestone was declared done while under-provisioning props the next milestone needed.

### Added

- `agent-team`: new run-mode gotcha on process ownership. Do NOT tell a teammate to kill a process you have not confirmed is theirs (match the shell-snapshot path, redirected log path, and cwd against the worker's own); a teammate refusing to touch an unowned process is correct behavior, not obstruction. A stray run in a separate compose project that self-tears-down is harmless.

## [0.16.0] - 2026-07-19

### Removed

- `agent-team`: retired the entire cmux/tmux pane-layout path: the `scripts/layout-team-panes.sh` helper, the per-spawn-wave layout routine, pane/surface identification and pane-title correlation, the `tmux capture-pane` monitoring, and the cmux presence-detection notes. The skill no longer assumes teammates are visible tmux panes.

### Changed

- `agent-team`: Mode 3 now leads with the **native background model** end to end. Teammates run as background agents (the Agent tool's default) and drive the flow via automatic completion/idle notifications plus `SendMessage`/`Task*`; the lead never polls and never reads a teammate's `.output` transcript. Pre-shutdown "is it mid-work?" checks use `TaskList` plus a status question plus `git status` on the worktree, instead of pane capture. Wedged-teammate recovery is `TaskStop({task_id})` instead of `tmux kill-pane`. Context-budget monitoring drops the pane-statusline `% of 1000k` readout (no native equivalent) for the task-boundary-count heuristic. Net: about 50 lines and one bundled script lighter.

## [0.15.1] - 2026-07-19

### Changed

- `agent-team`: rewrote Mode 3 (run) for the **implicit-team API**. Claude Code exposes one implicit team per session, so `team_name` is deprecated/ignored and `TeamCreate`/`TeamDelete` are absent (confirmed 2.1.178 through 2.1.215, where the Agent tool documents `team_name` as "Deprecated; ignored. The session has a single implicit team"). Spawns now use `Agent({name, subagent_type, model, prompt})`, coordination is `SendMessage` plus the `Task*` tools, and a teammate is retired with a graceful `shutdown_request`; there is nothing to create or delete. The old `TeamCreate`/`team_name`/`TeamDelete` flow is preserved as a one-paragraph "older build" fallback in Gotchas, instead of being the main prose with a band-aid gotcha telling readers to remap it.

## [0.15.0] - 2026-07-19

### Added

- `agent-team`: **per-role versioning + staleness detection.** Each role in `roles.yaml` now carries a `version:` integer, and generated `.claude/agents/<role>.md` files stamp it in frontmatter (verified empirically: Claude Code 2.1.215 loads and spawns a subagent whose frontmatter carries the custom `version:` key). On load in a repo that already has a team, the skill reports which agents trail the library; `update` mode diffs versions and replaces only the generic body. Repo-specific tuning now lives in a dedicated `## For this repo` tail that update/sync never overwrites, so the generic body is replaceable wholesale.
- `agent-team`: new **`reflect` mode** (`/agent-team reflect`). Spawns a read-only reviewer over the session's agents to propose refactors, new roles, and version bumps; findings only, gated on user confirmation. Offered (not auto-run) at the end of a substantial run, since Claude Code exposes no session-end hook.
- `agent-team`: **downstream builtin sync.** When `roles.yaml` itself changes, `update` mode now proposes propagating the generic-body change to any downstream app that vendors these role bodies as built-in templates, preserving each copy's local `## For this repo` tail and any app-owned roles. A downstream copy whose parser rejects unknown frontmatter keys carries the new body but needs its own change to store the `version:` stamp.

### Changed

- `agent-team`: backported a downstream project's parallel-mode `coder` contract into the library `coder` body (file-scope hard boundary; no `git commit` in parallel mode; the lead integrates, commits, and runs the repo-wide gate), reconciled with the clean-tree gate. Folded into `coder` `version: 1`.

## [0.14.0] - 2026-07-17

### Added

- `upgrade-advisor`: new **step 7 — audit the runtime**, and a matching verification mode. Steps 3-4 derive the grep list from the version *delta*, so the delta is a hard ceiling on what they can find: a symbol removed in a version you upgraded *through* is invisible to them, yet stays live in your code because a removed API only fails when its code path actually **runs** (a rarely-hit path fails silently for months). Real case that prompted this: an HA `2026.6.4 → 2026.7.2` evaluation was grep-clean across the whole delta with an empty Repairs list, so the verdict was "clean upgrade" — true and useless, because `light.turn_on`'s `kelvin` parameter had been removed back in **2026.3** and five call sites had been dead ~3 months. One `system_log/list` surfaced it plus two more broken automations. Step 7 says to read the system's own error surface (structured diagnostics over log tails; per-unit execution status where it exists, since a component can fail while the app stays green and smoke tests pass) and to **baseline before upgrading**, because without a baseline "the upgrade broke this" and "this was already broken" are indistinguishable. Also: new verdict `clean, but N pre-existing faults found` (none of the existing five fit that result, and "clean" wrongly implies "working"); the intro and `description` now name the two modes, so "I've already upgraded X" routes to verification rather than a changelog-only answer; and step 1 notes that a running service pins nothing in the repo (ask the runtime, and beware reading during a restart — it answers with the old version).
- `agent-team`: **re-derive the claim at the moment you assert it**, written into the workflow-doc template so `init` puts it in every repo. A PRD run lost ~6 correction rounds to one failure repeated 9x across every role including the lead: a claim that was true when checked, asserted later without re-checking. The logic was right nearly every time; the story rotted. Corollaries: a comment is an assertion and deserves a test's mutation; presence is not efficacy (two validators can both be right and appear to conflict because they asked different questions); the experiment that justifies a choice usually also bounds it; it hides in the artifacts with no gate on them. Plus the lead's share (relay findings as claims to check, not facts to apply) and the crossing gotcha's cheap fix: verify the artifact immediately before dispatching, not before composing.

## [0.13.1] - 2026-07-16

### Changed

- `upgrade-advisor`: review pass (skill-expert agent). Added a `stay put` verdict (not upgrading is a valid outcome — don't manufacture a reason to bump); handle security/CVE-driven upgrades (target = smallest version clearing the advisory, via GHSA/osv.dev/`npm audit`/`govulncheck`/`cargo audit`) and end-of-life/LTS as first-class drivers; step 1 now reports *every* file that pins the dependency and flags drift (Dockerfile + manifest + CI, monorepo per-package pins); classification table gains a **behavioral** row (changed default/semantics that grep can't catch) and the N/A row now caveats that grep-clean is high-confidence, not proof (dynamic/re-export/string-keyed/transitive usages). Replaced the redundant "Hard-won rules" (restated the workflow) with a tighter "Traps" section of non-obvious pitfalls (grep false-negatives, behavioral changes, do-nothing-is-valid, thin-changelog → compare-view/commit-log fallback). Trimmed the description.

## [0.13.0] - 2026-07-16

### Added

- `upgrade-advisor`: new flat skill. Evaluates whether and how to upgrade a tool, framework, library, or dependency. Discovers the currently pinned version (and the file it comes from), finds both the latest released and the latest *installable* version (a packager can lag upstream — that gap is itself the answer when it blocks the bump), reads the changelog across the whole version delta (not just the newest release), then grep-classifies each breaking change and deprecation against actual codebase usage so the report is filtered to what really applies here. Covers downstream/transitive compatibility (theme min_version, plugin peers, toolchain floor) and matches caution to blast radius (irreversible target → test-first). Output is a safe / blocked / needs-work verdict plus a checklist; investigate-only by default.
- `agent-team`: new `architect` role in the role library, informed by a survey of MetaGPT, Anthropic's planner guidance, and Claude Code subagent collections (wshobson ship-mate, VoltAgent). Three dispatch shapes: pre-implementation design with a named-section output contract (Approach with rejected alternatives, File map, Contracts with mermaid where prose is ambiguous, Risks, Handoff with acceptance criteria, Open questions), post-implementation architectural-fit review, and PRD writing/review (architecture sections plus parallelism-friendly milestone decomposition when writing; feasibility, hidden coupling, independent shippability when reviewing). Halt-and-escalate triggers (external API contracts, data-affecting schema changes, auth-model changes, scope creep, insufficient info); deliverables-not-path principle (no pseudo-code diffs); writes design docs/ADRs only, never source code. SKILL.md wired: include rule (design surface incl. prds/, or multi-component repo), prompt tuning, strong model tier, dispatch guidance (design before coder on non-trivial tasks, fit-pass with the review wave, PRD flows).

### Changed

- `agent-team`: guardrails adopted from vfarcic/dot-agent-deck's applied config. `coder`: clean-tree gate before reporting done (`git status` verified, never done with uncommitted changes) and an anti-test-gaming rule (make tester-authored failing tests pass by changing production code only; a wrong test gets reported, not edited). `tester`: test-authoring discipline (extend > modify > new; assert on observable end-state so tests survive refactors; RED tests must fail for the right reason, commit them on their own, and report the exact failure signature). `release`: bounded review-wait (gate settles on CI green + reviewer posted, or a ~5-minute window elapsing; advisory comments summarized to the lead, changes-requested is a stop).

### Fixed

- `agent-team`: `roles.yaml` was not parseable as strict YAML (tester `description` contained an unquoted `: `); quoted it. Never surfaced because the skill reads the file as text, but the file should be honest YAML.

## [0.12.0] - 2026-07-09

### Added

- `done`: new flat skill, moved here from a private skills repo. End-of-session wrap-up prompt: checks `git status` (plus unpushed commits via `git log @{u}..`) across every working directory touched in the session, reviews the session for unfinished work, and reports a plain verdict on whether the session can be closed. Read-only by contract; it never commits, pushes, or edits anything to perform the check. Contained no private references beyond its own source-of-truth path, which was rewritten for this repo.

## [0.11.3] - 2026-07-05

### Changed

- `agent-team`: model guidance rewritten — the role file's `model:` frontmatter DEFINES a role's tier but is not reliably honored at spawn (observed: a `model: sonnet` documenter ran on the parent session's model); the lead must ENFORCE it by passing the Agent tool's `model` parameter on every spawn/respawn. Version-pinned auto-mode model lists (Sonnet 4.6/Opus 4.6/4.7) replaced with durable tier guidance (strong tier for reasoning-heavy roles, mid tier for mechanical, smallest tier banned) plus "verify the current auto-mode list in the Claude Code docs" — the old list predated the Claude 5 family.
- `agent-team`: new gotcha — `.claude/agents/<role>.md` files added mid-session are spawnable immediately, no session restart needed.

## [0.11.2] - 2026-07-05

### Added

- `agent-team`: `web-ux` role gains "agent-browser operational notes" — hard-won CLI gotchas from the role's first production run: absolute paths for screenshots (relative writes land in agent-browser's own cwd), `JSON.stringify` in `eval` (bare objects return `{}`), scoped-snapshot refs over `find role --name` (accessible-name collisions), refs staling on navigation, `drag` with temp `data-*` tagging for selector-less cards, inner-overflow scrolling via `scrollLeft`, IPv6-only dev-server binds (`localhost` vs `127.0.0.1`), and full-page `open` resetting SPA/mock state.

## [0.11.1] - 2026-07-05

### Changed

- `agent-team`: `web-ux` role gains a MUTATION SAFETY block — a real browser means real side effects, so the role must never perform destructive or state-mutating actions (delete buttons, merges, sends, payments) against a real backend unless the dispatch states the user explicitly permitted that exact action. Target priority: mock/demo build → disposable dummy-data stack → real stack read-only (destructive controls exercised only up to the confirmation step). Mutation-only-provable flows are reported not-validated with a proposal to spin up a mock instance. SKILL.md's dispatch guidance updated to prefer mock/isolated targets and relay the proposal/permission ask to the user.

## [0.11.0] - 2026-07-05

### Added

- `agent-team`: new `web-ux` role in the role library — a web UX expert that validates web-interface work by driving it in a real browser via the `agent-browser` CLI (navigate, interact, a11y-tree snapshots, screenshots), reviews five lenses (flow integrity, accessibility, visual/token consistency, responsiveness, copy), and proposes scoped refactor improvements as `Enhancement` findings. Read-only, opus, triggered by web-UI repo signals (`web/`, `frontend/`, vite/next/tailwind configs, `*.tsx`/`*.vue`/`*.svelte`). SKILL.md init/tuning/dispatch sections updated to cover it (dispatch in the reviewer/auditor wave with a reachable URL for the running UI).
- `agent-team` (from 2026-07-05 session, previously untagged commit): gotchas for false `teammate_terminated` notices (only protocol `shutdown_approved` proves termination; concurrent-writer guard in respawn prompts), crossed nudge/report message protocol, and the single-worktree sequential writer-token pattern.

## [0.10.7] - 2026-06-16

### Added

- `agent-team`: Gotchas now cover a background teammate's `SendMessage({to: "main"})` report bouncing: the lead receives only the `idle_notification` (a summary preview), not the findings body. Do not act on the summary; SendMessage the (idle, resumable) teammate to re-send its full findings to `main`, and tell teammates in their spawn prompt to fall back to replying directly to the lead if `to: main` bounces. Observed repeatedly 2026-06-16 across multiple background review agents.
- `agent-team`: the cmux "Re-identifying surfaces" guidance now warns that the lead's OWN pane is titled by its current rendered content (e.g. "Teammate shutdown notifications"), not "Claude Code", and a bystander can itself be titled "Claude Code", so the lead is identified authoritatively by `cmux identify`'s `caller.surface_ref`, never by pane title; only the teammate panes are title-correlated. Observed 2026-06-16.

## [0.10.6] - 2026-06-16

### Added

- `agent-team`: SKILL.md "Parallel same-repo waves" now requires verifying a worker branch's ref equals the worker's last reported SHA before merging it (`git rev-parse <branch>`; `git worktree list` must show the branch at that SHA, not `(detached HEAD)`). A follow-up commit made on a detached HEAD leaves the branch ref behind, so `git merge <branch>` silently integrates the stale pre-fix code and drops the follow-up; tests still pass when the dropped delta is additive, so it is invisible without the check. Observed 2026-06-16: a coder's MEDIUM trace-read security fix vanished from a milestone merge because its hardening commit sat on a detached HEAD, caught only later by a docs fact-check against the code. Fix: merge the reported SHA directly, or confirm the ref first, then grep the integration tree for a signature from each follow-up.
- `agent-team`: Gotchas now note that current Claude Code (observed 2.1.178) exposes a single implicit team rather than the `TeamCreate` API — `team_name` is deprecated/ignored and `TeamCreate`/`TeamDelete` are absent; spawn via `Agent({name, subagent_type})` + coordinate via `SendMessage`/`Task*`. The `TeamCreate`-centric Mode 3 prose predates this; a full rewrite is a separate pending pass.

## [0.10.5] - 2026-06-16

### Fixed

- `agent-team`: `scripts/layout-team-panes.sh` now defends the documented "pass surfaces as separate args" footgun. A teammate arg containing whitespace means the caller joined the surfaces into one string ("surface:8 surface:9 ..."); the script now detects that (a surface ref never contains whitespace), re-splits on whitespace to recover the intended refs, and warns so the caller fixes the invocation. Observed 2026-06-16: a space-joined invocation made every per-surface cmux op fail with "Invalid surface handle" and the reshape bail to a confusing LAYOUT-MISS, while `equalize_splits` incidentally evened the geometry — so the layout looked fine but the script reported a miss. Separate args remains the contract; this is a safety net, not a license to join.

## [0.10.4] - 2026-06-16

### Fixed

- `agent-team`: `scripts/layout-team-panes.sh` `verify()` now gates on layout EVENNESS, not just shape, so the idempotent early-return no longer reports "LAYOUT-OK (already canonical)" on a shape-correct-but-skewed layout and skips equalization. It additionally asserts the left/right split is roughly even (lead width 30-62% of span, catching both a squeezed lead and a width-hogging lead) and the teammate strips are roughly equal height ((maxH-minH)/maxH < 0.35). Tolerances are generous so a near-even layout is not needlessly re-reshaped (a reshape itself spawns strays). Motivated 2026-06-16 by a fresh spawn wave that left the lead at ~23% width; the prior shape-only verify caught that particular case via the lead-width-vs-span boundary check, but a shape-correct right column with unequal strips (e.g. 80/20) would have falsely passed.

## [0.10.3] - 2026-06-15

### Added

- `agent-team`: SKILL.md Step 3.5 now documents how to re-identify teammate surfaces after a RECYCLE (a teammate shut down + respawned). The before/after `pane.list` diff is unreliable across a recycle because the terminated teammate frees a surface and cmux often respawns a stray shell into the emptied pane, so "new surfaces" no longer equals "the new teammate" (observed 2026-06-15 recycling the coder at a milestone boundary). The reliable disambiguator: correlate tmux pane titles (`tmux list-panes -a -F '#{pane_left},#{pane_top}  #{pane_id}  #{pane_title}'` — live agent panes are titled by teammate name) with the cmux `pane.list` `pixel_frame` (x,y) ordering to map each live agent to its surface, then pass lead + the live-teammate surfaces to the layout script.

## [0.10.2] - 2026-06-15

### Fixed

- `agent-team`: SKILL.md Step 3.5 no longer tells the team-lead to run a bare `cmux` to find the lead/teammate surfaces. Under the claude-teams launcher the cmux CLI is off PATH, so `cmux identify` / `cmux rpc pane.list` error out and make the lead wrongly conclude "not under cmux" and skip the layout entirely (observed 2026-06-15). The lead now resolves `$CMUX` via the app-bundle fallback (`/Applications/cmux.app/Contents/Resources/bin/cmux`, the same resolution the bundled `layout-team-panes.sh` already uses) and detects launcher presence from the `$TMUX` socket name (`*cmux-claude-teams*`), never from a `cmux identify` exit code. The script itself was already correct; this aligns the prose the lead executes with it.

## [0.10.1] - 2026-06-15

### Fixed

- `agent-team`: `scripts/layout-team-panes.sh` no longer reports a spurious LAYOUT-MISS when the cmux window has a global chrome/sidebar x-offset. `verify()` now measures pane geometry relative to the layout origin (`ox` = minimum pane x) and span (`cw - ox`) instead of assuming the lead pane starts at absolute x≈0. An offset layout (observed at 216px) was perfectly canonical yet exited 3; the relative check passes it. Backward-compatible (offset 0 reduces to the prior absolute checks) and does not weaken genuine-miss detection (those still fail on pane count / op errors).

## [0.10.0] - 2026-06-14

### Added

- `agent-team`: bundled `scripts/layout-team-panes.sh`, which normalizes the cmux pane layout after a spawn wave (team-lead on the left half, teammate panes as equal right-column strips, bystanders stacked in the left column). It is idempotent (a no-op when the layout is already canonical), self-verifying (pane count + lead-left + teammates-right geometry), cleans up the stray shells cmux respawns into emptied panes (via `close-surface`), polls the eventually-consistent pane tree to confirm each structural op landed before the next, and is a clean no-op outside the cmux launcher. On failure it exits 3 (LAYOUT-MISS) and saves a `pane.list` snapshot under `~/.claude/cmux-layout-misses/`.

### Changed

- `agent-team`: SKILL.md Step 3.5 now calls the bundled layout script instead of walking the manual move-surface/split-off recipe inline, and documents a required self-improving loop: a LAYOUT-MISS (or a discovered bug or a better cmux primitive) goes through `/dot-ai-reflect agent-team` to fold the fix into the script itself, using the captured snapshots as input.

## [0.9.0] - 2026-06-13

### Added

- `agent-team`: the documenter role now self-verifies after a large doc change (a migration or relocation) before reporting done — content fidelity (diff the pre-change source against the new corpus), link integrity, inbound-reference fixes (other docs, CLAUDE.md/CONTRIBUTING.md), and accuracy-vs-source — and points docs at any local-dev setup a reader needs so a relocated instruction never dead-ends.
- `agent-team`: SKILL.md Step 4 documents a fidelity-first review pass for documentation migrations (five lenses: fidelity, link integrity, accuracy, structure, newcomer-UX), with agent count scaled to the change size.

## [0.8.0] - 2026-06-13

### Changed

- `agent-team`: the documenter role now carries the terse-README + `docs/` house style (README as a launchpad, reference detail in a `docs/` folder), proposes a README-to-`docs/` migration when a repo diverges (gated on user confirmation, never silent), and maintains an `ARCHITECTURE.md` for repos with non-trivial architecture (skipping small/simple repos where the README conveys the shape).
- `agent-team`: run-mode keeps the `.claude/agent-team-tasks/` artifacts on the work branch (never the default branch), and the team-lead never deletes another session's team state.

## [0.7.1] - 2026-06-13

### Fixed

- `scripts/validate_skills.py` now skips `*.example.md` files (e.g. `CLAUDE.example.md`), which are docs, not skills. The v0.7.0 push failed the `test` workflow because the validator treated the frontmatter-less example as an invalid skill.

## [0.7.0] - 2026-06-13

### Added

- `CLAUDE.example.md` at the repo root: a generic starter for a global `~/.claude/CLAUDE.md`, extracted and genericized from a personal config. Contains only general AI-collaboration guidance (parallel tool calls, truth-over-agreement, confirm-before-changing, no-corner-cutting, best-practice-first, the Documentation Update Trigger and Conflicting Instructions patterns). No hosts, paths, repo names, or tool-specific setup. It is a plain doc, not a skill (no frontmatter, so `dot-ai skills generate` ignores it).

## [0.6.0] - 2026-06-13

### Added

- `agent-permissions`: bundled `config.example` — a sanitized starter Dippy config (generic safe-defaults: read-only allows, write/destructive `ask`/`deny`, secret-write `deny-redirect` guards, the never-allow-interpreters rule, and the auto-mode `[ASK]` convention). Contains no host/path/integration specifics; copy to `~/.dippy/config` and adapt. Referenced from the skill's Dippy Config Format section.

## [0.5.0] - 2026-06-13

### Added

- `agent-permissions` folder skill, migrated from a private skills repo and genericized: manage an AI coding agent's permissions via [Dippy](https://github.com/ldayton/Dippy) (Bash/MCP `allow`/`ask`/`deny` rules, file redirects) and `settings.json` (Read/WebFetch/Skill). Bundles `dippy-with-auto-fallback.sh`, the PreToolUse wrapper that implements the auto-mode `[ASK]` escalation convention (in `auto` permission mode only `ask` rules whose reason contains `[ASK]` prompt the human; everything else falls through to the agent's own classifier). Local paths in the body are examples — adapt them to your own setup; hook `command` strings must be absolute (Claude Code does not expand `~`).

## [0.4.0] - 2026-06-13

### Added

- cmux skill suite (8 folder skills), migrated from a private skills repo and genericized: `cmux` (topology/routing control), `cmux-browser` (browser automation, with `templates/`), `cmux-customization`, `cmux-diagnostics` (with a bundled `cmux-diagnostics` script), `cmux-keyboard-shortcuts`, `cmux-markdown`, `cmux-settings` (with a bundled `cmux-settings` script), and `cmux-workspace`. All track upstream `manaflow-ai/cmux` (`skills/cmux*`); re-sync from upstream rather than authoring from scratch.

## [0.3.2] - 2026-06-13

### Fixed

- `agent-team`: cmux pane-layout detection no longer silently skips. The `claude-teams` launcher puts only shim dirs on PATH (a `tmux`/`claude` shim), so `command -v cmux` returns false even while running under cmux, which skipped the entire Step 3.5 layout fix and left the team-lead squeezed in a full-width stack. Detect the launcher via its `$TMUX` socket and resolve the cmux CLI with an app-bundle fallback (`/Applications/cmux.app/Contents/Resources/bin/cmux`), then use the resolved `"$CMUX"` path through the verify and rebuild steps.

## [0.3.1] - 2026-06-12

### Changed

- `agent-team`: `spec-keeper` keeps `specs/human.md` terse (short, skimmable bullets, one line per requirement) so humans can read and confirm it at a glance; detail and rationale go to `specs/ai.md`.

## [0.3.0] - 2026-06-12

### Added

- `agent-team`: new `fact-checker` role for adversarial claim verification. Opt-in and read-only: extracts checkable claims from docs, reports, diffs, and teammate outputs, verifies each against the most authoritative source (code over prose, command output for behavior claims, primary sources for external facts), and reports per-claim verdicts (VERIFIED / REFUTED / UNVERIFIABLE) with evidence. Run-mode dispatches it in the reviewer/auditor wave; refuted claims are blocking.

## [0.2.0] - 2026-06-11

### Added

- `agent-team`: new `spec-keeper` role for rebuild-from-specs tracking. Maintains `specs/human.md` (user-stated requirements, the binding contract; edits gated on user confirmation via the lead) and `specs/ai.md` (AI design decisions, auto-applied). The lead passes a user-vs-AI provenance breakdown on dispatch; spec sync runs after review and audit.

### Changed

- `agent-team`: run-mode hardening from live sessions: pin reviews to commit SHAs, require commit-and-report-SHA on post-done dispatches, forward standby pre-flags to the coder mid-implementation, releaser default-branch drift reconciliation, worktree cleanup and lint-cache gotchas, stall-nudge guidance, and task-list-loss resilience.

## [0.1.0] - 2026-06-10

### Added

- `agent-team` skill (folder skill: `SKILL.md` plus `roles.yaml`): auto-generate and run a per-repo Claude Code agent team, migrated from a private skills repo and genericized.

### Changed

- `reflect`: use a skill's `source:` frontmatter to locate its repository before editing.
- `reflect`: detect trigger misfires (fix the `description`, not just the body), add a "do not capture" filter for one-off/context-specific signals, and add a consolidation pass to curb skill bloat.
- README: skills may be folders (`<name>/SKILL.md` plus supporting files), supported since dot-ai v1.21.0.

## [0.0.1] - 2026-06-07

### Added

- Initial public release.
- `reflect` skill: analyze a session and propose, then apply, improvements to the skill that was used.
- Skill frontmatter validator (`scripts/validate_skills.py`), run in CI on every push and pull request.

[0.3.1]: https://github.com/vtmocanu/skills/releases/tag/v0.3.1
[0.3.0]: https://github.com/vtmocanu/skills/releases/tag/v0.3.0
[0.2.0]: https://github.com/vtmocanu/skills/releases/tag/v0.2.0
[0.1.0]: https://github.com/vtmocanu/skills/releases/tag/v0.1.0
[0.0.1]: https://github.com/vtmocanu/skills/releases/tag/v0.0.1
