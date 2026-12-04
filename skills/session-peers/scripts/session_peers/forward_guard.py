"""Refuse a Codex thread's direct copy of an answer its shim will forward anyway.

A Codex turn that answers a tagged session-peers message has its final message
forwarded to the verified requester by the thread's shim. A direct `send` to
that same requester during the turn is a second delivery of the same answer:
it costs the recipient a second message and the sender a second reply. This
module answers one question, read-only: does the live shim for this thread
hold an open turn whose verified requester is this recipient?

Every missing or stale piece of evidence answers "no", so the guard only ever
removes a redundant copy and never blocks a message that would otherwise be
the only one delivered.
"""

from __future__ import annotations

import json
import os

from . import claude as sp_claude
from . import codex as sp_codex
from . import lifecycle as sp_lifecycle
from . import rollout as sp_rollout
from . import runtime as sp_runtime
from . import storage as sp_storage

OVERRIDE_FLAG = "--after-forward-failure"
# A live shim keeps its checkpoint close to the rollout's end; more unread
# history than this means the checkpoint is stale, so the send is kept.
MAX_CATCHUP_BYTES = 8 * 1024 * 1024


def forwarded_requester(thread_id):
    """The verified requester record the shim will forward this turn's answer to, else None."""
    if not thread_id or not sp_lifecycle.shim_pid(thread_id):
        return None
    try:
        state = sp_runtime.read_json(sp_storage.thread_state_path(thread_id), {}) or {}
        tail_state = state.get("tail")
        if not isinstance(tail_state, dict):
            return None
        thread = sp_codex.resolve_thread(thread_id, require_live=False)
        path = (thread or {}).get("rollout_path")
        if not path:
            return None
        tail = _verified_tail(path, tail_state)
        if tail is None or tail.open_turn is None:
            return None  # the turn completed or was aborted: nothing will be forwarded
        tag = (tail.pending.get(tail.open_turn) or {}).get("tag") or {}
        reply_socket, sid = tag.get("reply"), tag.get("sid")
        if not reply_socket or not sid or not sp_claude.socket_path_ok(reply_socket):
            return None
        rec = sp_claude.claude_record_by_socket(reply_socket, sp_claude.live_claude_records())
        if rec is None or rec.get("sessionId") != sid:
            return None
        return rec
    except Exception as exc:  # noqa: BLE001 - any doubt keeps the send
        sp_runtime.log("forward guard skipped: %s" % exc)
        return None


def _verified_tail(path, tail_state):
    """The checkpoint read forward to the rollout's end, or None when that cannot be verified.

    A private copy: the checkpoint can lag the rollout, so it is read forward
    with the shim's own turn parser and never written back. The bytes come
    from one opened-file snapshot, bounded before they are read: no shrink, a
    catch-up under MAX_CATCHUP_BYTES, every byte up to the snapshot read, the
    last one a newline, and the file unchanged and still at that path after
    the read. Anything else keeps the send.
    """
    try:
        cursor = int(tail_state.get("cursor") or 0)
        with open(path, "rb") as fh:
            before = os.fstat(fh.fileno())
            size = before.st_size
            if size < cursor or size - cursor > MAX_CATCHUP_BYTES:
                return None
            fh.seek(cursor)
            data = fh.read(size - cursor)
            after = os.fstat(fh.fileno())
        current = os.stat(path)
    except (OSError, TypeError, ValueError):
        return None
    if len(data) != size - cursor or (data and not data.endswith(b"\n")):
        return None
    snapshot = (before.st_size, before.st_mtime_ns, before.st_ino, before.st_dev)
    if snapshot != (after.st_size, after.st_mtime_ns, after.st_ino, after.st_dev) or (
            (current.st_ino, current.st_dev) != (before.st_ino, before.st_dev)):
        return None
    tail = sp_rollout.RolloutTail.from_state(path, json.loads(json.dumps(tail_state)))
    lines = [part.decode("utf-8", "replace") for part in data.split(b"\n") if part.strip()]
    tail._read_lines = lambda: iter(lines)  # the parser reads this snapshot, not the file again
    tail.poll(emit_events=False)
    return tail


def refusal(thread_id, recipient_sid):
    """A one-line refusal when ``recipient_sid`` will already get this turn's answer, else None."""
    if not recipient_sid:
        return None
    rec = forwarded_requester(thread_id)
    if rec is None or rec.get("sessionId") != recipient_sid:
        return None
    return (
        "refused: %s asked this turn, and the shim forwards your final message to it. "
        "Put the answer in your final message instead; pass %s only if that "
        "forwarding failed.\n" % (rec.get("name") or recipient_sid, OVERRIDE_FLAG)
    )
