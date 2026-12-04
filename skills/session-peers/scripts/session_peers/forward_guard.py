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

from . import claude as sp_claude
from . import codex as sp_codex
from . import lifecycle as sp_lifecycle
from . import rollout as sp_rollout
from . import runtime as sp_runtime
from . import storage as sp_storage

OVERRIDE_FLAG = "--after-forward-failure"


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
        # A private copy: the checkpoint can lag the rollout, so read forward
        # from it with the shim's own boundary parser, and never write it back.
        tail = sp_rollout.RolloutTail.from_state(path, json.loads(json.dumps(tail_state)))
        tail.poll(emit_events=False)
        if tail.open_turn is None:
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
