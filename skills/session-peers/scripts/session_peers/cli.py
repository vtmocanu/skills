"""Cli for the session-peers CLI."""

from __future__ import annotations
import argparse
import sys
from . import constants as sp_constants
from . import reply_wake as sp_reply_wake
from . import inbox as sp_inbox
from . import journal as sp_journal
from . import watches as sp_watches
from . import diagnostics as sp_diagnostics, lifecycle as sp_lifecycle
from . import shim as sp_shim
from . import channels as sp_channels
from . import buddy as sp_buddy, hooks as sp_hooks, maintenance as sp_maintenance, messaging as sp_messaging, topics as sp_topics, web as sp_web

# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------


def build_parser():
    p = argparse.ArgumentParser(
        prog="peers.py",
        description="Cross-session messaging between Claude Code, Codex CLI and OpenCode.",
    )
    sub = p.add_subparsers(dest="command")

    from . import ledger
    ledger.register(sub)

    _register_list(sub)
    _register_inbox(sub)
    _register_journal(sub)
    _register_watch(sub)

    _register_messaging(sub)

    _register_lifecycle(sub)

    _register_budget(sub)

    _register_buddy(sub)

    _register_hooks(sub)

    _register_topics(sub)

    _register_channels(sub)

    _register_lifecycle_channels(sub)

    _register_maintenance(sub)

    return p


def add_message_source(parser):
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--message", help="the message body")
    group.add_argument(
        "--message-file", metavar="PATH", help="read the message body from PATH"
    )


def _register_list(sub):
    p_list = sub.add_parser("list", help="live Claude sessions, Codex threads and recent OpenCode sessions")
    p_list.add_argument("--json", action="store_true", help="machine-readable output")
    p_list.set_defaults(func=sp_diagnostics.cmd_list)


def _register_inbox(sub):
    parser = sub.add_parser("inbox", help="own OpenCode queued input and the critical-message journal")
    commands = parser.add_subparsers(dest="inbox_cmd", required=True)
    listing = commands.add_parser("list", help="read queued peers without consuming input")
    listing.add_argument("--all", action="store_true", help="include locally handled messages")
    listing.add_argument("--json", action="store_true")
    listing.set_defaults(func=sp_inbox.cmd_inbox)
    context = commands.add_parser("context", help="bounded read-only summary for the optional OpenCode hook")
    context.add_argument("--json", action="store_true")
    context.set_defaults(func=sp_inbox.cmd_inbox)
    for name in ("handled", "status"):
        command = commands.add_parser(name, help="mark or check a local handled sender/message pair")
        command.add_argument("sender", help="typed sender address from the message metadata")
        command.add_argument("message_id", help="logical peer message UUID, not native msg_ id")
        command.add_argument("--json", action="store_true")
        command.set_defaults(func=sp_inbox.cmd_inbox)
    # The journal subcommands take no --as and no --from-thread: the caller is
    # the session whose environment runs the command.
    get = commands.add_parser("get", help="read one critical message addressed to this session")
    get.add_argument("message_id", metavar="MSG_ID")
    get.add_argument("--json", action="store_true")
    get.set_defaults(func=sp_journal.cmd_inbox_journal)
    journal = commands.add_parser("journal", help="metadata of this session's unacknowledged critical messages")
    journal.add_argument("--all", action="store_true", help="include acknowledged messages")
    journal.add_argument("--json", action="store_true")
    journal.set_defaults(func=sp_journal.cmd_inbox_journal)
    acks = commands.add_parser("acks", help="per-recipient acknowledgement state of one message")
    acks.add_argument("message_id", metavar="MSG_ID")
    acks.add_argument("--json", action="store_true")
    acks.set_defaults(func=sp_journal.cmd_inbox_journal)
    handover = commands.add_parser("handover", help="let a successor session act for this one")
    handover.add_argument("--to", required=True, metavar="cc:<uuid>|codex:<uuid>|oc:<ses_id>",
                          help="the successor's full typed identity (names are refused)")
    handover.add_argument("--json", action="store_true")
    handover.set_defaults(func=sp_journal.cmd_inbox_journal)


def _register_journal(sub):
    record = sub.add_parser("record", help="record a critical message for peers without sending it")
    record.add_argument(
        "--to", required=True, action="append", metavar="cc:<name|uuid>|codex:<name|uuid>|oc:<title|ses_id>|buddy",
        help="a recipient; repeat for several (at most %d)" % sp_constants.JOURNAL_MAX_RECIPIENTS,
    )
    add_message_source(record)
    record.add_argument("--json", action="store_true", help="machine-readable result")
    record.set_defaults(func=sp_journal.cmd_record)
    ack = sub.add_parser("ack", help="acknowledge a critical message after acting on it")
    ack.add_argument("message_id", metavar="MSG_ID")
    ack.add_argument("--for", dest="for_slot", metavar="cc:<uuid>|codex:<uuid>|oc:<ses_id>",
                     help="the recipient slot, when this session covers several by handover")
    ack.add_argument("--json", action="store_true")
    ack.set_defaults(func=sp_journal.cmd_ack)


def _register_watch(sub):
    parser = sub.add_parser('watch', help='bounded owner-only poller receipts and optional one-shot self notification')
    commands = parser.add_subparsers(dest='watch_cmd', required=True)
    start = commands.add_parser('start', help='run an already-authorized read-only poller detached, once')
    start.add_argument('--task', required=True)
    start.add_argument('--timeout', required=True, type=float)
    start.add_argument('--wake', action='store_true', help='consent to one own-session notification on exit/timeout')
    start.add_argument('argv', nargs=argparse.REMAINDER)
    start.set_defaults(func=sp_watches.cmd_watch)
    listing = commands.add_parser('list', help='read this owner\'s durable observation receipts')
    listing.add_argument('--json', action='store_true')
    listing.set_defaults(func=sp_watches.cmd_watch)
    ack = commands.add_parser('handled', help='record actual continuation or blocker, not transport acceptance')
    ack.add_argument('watch_id')
    ack.add_argument('--next', required=True)
    ack.add_argument('--lost', action='store_true', help='explicitly record lost/unknown observer coverage, not task success')
    ack.set_defaults(func=sp_watches.cmd_watch)


def _register_messaging(sub):
    p_send = sub.add_parser("send", help="send one message in either direction")
    p_send.add_argument(
        "--to",
        required=True,
        metavar="codex:<name|uuid>|cc:<name|uuid>|oc:<title|ses_id>|buddy",
        help="the peer",
    )
    add_message_source(p_send)
    p_send.add_argument(
        "--from-thread", metavar="UUID", help="the Codex thread sending (cc: targets)"
    )
    p_send.add_argument("--from-name", metavar="NAME", help="sender name for the tag")
    p_send.add_argument("--from-sid", metavar="ID", help="sender session id for the tag")
    p_send.add_argument(
        "--from-socket", metavar="PATH", help="sender socket for the reply tag"
    )
    p_send.add_argument("--json", action="store_true", help="machine-readable result")
    p_send.add_argument("--record", action="store_true",
                        help="also record the message in the critical-message journal before sending")
    p_send.add_argument("--wake", action="store_true", help="allow an OpenCode recipient to run without a TUI")
    p_send.add_argument("--allow-reply-wake", nargs="?", const=600, type=float, metavar="SECONDS",
                        help="consent to one matching reply waking this OpenCode sender (default 600s, max 3600s)")
    p_send.add_argument("--in-reply-to", metavar="MESSAGE_ID", help="consume an exact request's one-shot reply-wake grant")
    p_send.add_argument("--after-forward-failure", action="store_true",
                        help="Codex: send directly to the session that asked this turn, only after the "
                             "shim's forwarding of the final message failed")
    p_send.set_defaults(func=sp_messaging.cmd_send)

    p_revoke = sub.add_parser("reply-wake", help="revoke requester-consented reply wake")
    p_revoke.add_argument("action", choices=["revoke"])
    p_revoke.add_argument("message_id")
    p_revoke.set_defaults(func=sp_reply_wake.cmd_revoke)

    p_ask = sub.add_parser(
        "ask", help="send a correlated request to Claude or OpenCode and wait for its reply"
    )
    p_ask.add_argument(
        "--to", required=True, metavar="cc:<name|uuid>|oc:<title|ses_id>|buddy", help="the Claude or OpenCode peer"
    )
    add_message_source(p_ask)
    p_ask.add_argument(
        "--from-thread",
        metavar="UUID",
        help="the Codex thread asking (defaults to CODEX_THREAD_ID)",
    )
    p_ask.add_argument(
        "--timeout",
        type=float,
        help="seconds to wait (default: 600; maximum: 3600)",
    )
    p_ask.add_argument("--json", action="store_true", help="machine-readable result")
    p_ask.add_argument("--wake", action="store_true", help="allow a non-buddy OpenCode recipient to run")
    p_ask.set_defaults(func=sp_messaging.cmd_ask)

    p_reply = sub.add_parser(
        "reply", help="reply exactly once to a pending correlated request"
    )
    p_reply.add_argument("--request", required=True, metavar="UUID")
    add_message_source(p_reply)
    p_reply.add_argument("--json", action="store_true", help="machine-readable result")
    p_reply.set_defaults(func=sp_messaging.cmd_reply)

    p_dispatch = sub.add_parser(
        "dispatch",
        help="send a correlated request to Claude or OpenCode and return immediately",
    )
    p_dispatch.add_argument(
        "--to", required=True, metavar="cc:<name|uuid>|oc:<title|ses_id>|buddy", help="the Claude or OpenCode peer"
    )
    add_message_source(p_dispatch)
    p_dispatch.add_argument(
        "--from-thread",
        metavar="UUID",
        help="the Codex thread dispatching (defaults to CODEX_THREAD_ID)",
    )
    p_dispatch.add_argument(
        "--timeout",
        type=float,
        help="request lifetime in seconds (default: 600; maximum: 3600)",
    )
    p_dispatch.add_argument(
        "--json", action="store_true", help="machine-readable result"
    )
    p_dispatch.set_defaults(func=sp_messaging.cmd_dispatch)
    p_dispatch.add_argument("--wake", action="store_true", help="allow a non-buddy OpenCode recipient to run")

    p_await = sub.add_parser(
        "await", help="consume the reply to a dispatched request by its id"
    )
    p_await.add_argument("--request", required=True, metavar="UUID")
    p_await.add_argument(
        "--from-thread",
        metavar="UUID",
        help="the Codex thread that dispatched it (defaults to CODEX_THREAD_ID)",
    )
    p_await.add_argument(
        "--timeout",
        type=float,
        help="seconds this call waits, distinct from the request lifetime "
        "(default: 600; maximum: 3600)",
    )
    p_await.add_argument("--json", action="store_true", help="machine-readable result")
    p_await.set_defaults(func=sp_messaging.cmd_await)

    p_wait = sub.add_parser("wait", help="wait for a Claude or OpenCode peer to be idle or busy")
    p_wait.add_argument(
        "--for", dest="for_peer", required=True, metavar="cc:<name|uuid>|oc:<title|ses_id>|buddy"
    )
    p_wait.add_argument(
        "--state", choices=("idle", "busy"), default="idle", help="target state"
    )
    p_wait.add_argument(
        "--timeout",
        type=float,
        help="seconds to wait (default: 600; maximum: 3600)",
    )
    p_wait.add_argument("--json", action="store_true", help="machine-readable result")
    p_wait.set_defaults(func=sp_messaging.cmd_wait_peer)


def _register_lifecycle(sub):
    p_shim = sub.add_parser("shim", help="run as one Codex thread's peer (foreground)")
    p_shim.add_argument("--thread", required=True, metavar="UUID")
    p_shim.set_defaults(func=sp_shim.cmd_shim)

    p_up = sub.add_parser("up", help="register a thread and start its shim")
    p_up.add_argument("target", nargs="?", metavar="name|uuid")
    p_up.set_defaults(func=sp_lifecycle.cmd_up)

    p_down = sub.add_parser("down", help="stop a shim; with a target, unregister it")
    p_down.add_argument("target", nargs="?", metavar="name|uuid")
    p_down.set_defaults(func=sp_lifecycle.cmd_down)

    p_restart = sub.add_parser(
        "restart",
        help="restart a shim on the current code, keeping its reply budget and grants",
    )
    p_restart.add_argument("target", metavar="name|uuid")
    p_restart.set_defaults(func=sp_lifecycle.cmd_restart)


def _register_budget(sub):
    p_budget = sub.add_parser("budget", help="reply budget maintenance")
    bsub = p_budget.add_subparsers(dest="budget_cmd")
    p_reset = bsub.add_parser("reset", help="clear a thread's reply budget")
    p_reset.add_argument("thread", metavar="name|uuid|buddy")
    p_reset.set_defaults(func=sp_buddy.cmd_budget)
    p_allow = bsub.add_parser(
        "allow", help="let one requester receive up to N consecutive replies"
    )
    p_allow.add_argument("thread", metavar="name|uuid|buddy")
    p_allow.add_argument(
        "--replies",
        type=int,
        required=True,
        metavar="N",
        help="total consecutive replies for this sequence (1..%d)" % sp_constants.BUDGET_ALLOW_MAX,
    )
    p_allow.add_argument(
        "--for-session",
        metavar="UUID",
        help="the requesting Claude session (default: the calling session)",
    )
    p_allow.add_argument(
        "--as", dest="as_identity", metavar="cc:<uuid>|codex:<uuid>|oc:<ses_id>",
        help="the calling session, when it cannot be detected",
    )
    p_allow.set_defaults(func=sp_buddy.cmd_budget)
    p_budget.set_defaults(func=sp_buddy.cmd_budget, budget_cmd=None, thread=None)


def _register_buddy(sub):
    p_buddy = sub.add_parser("buddy", help="bind, show, ping or clear this session's buddy")
    p_buddy.add_argument(
        "--as", dest="as_identity", metavar="cc:<uuid>|codex:<uuid>|oc:<ses_id>",
        help="the calling session, when it cannot be detected",
    )
    p_buddy.add_argument("--json", action="store_true", help="machine-readable output")
    buddy_sub = p_buddy.add_subparsers(dest="buddy_cmd")

    def buddy_action(name, help_text, **kwargs):
        parser = buddy_sub.add_parser(name, help=help_text, **kwargs)
        # SUPPRESS: an option given before the action must survive the subparser.
        parser.add_argument(
            "--as", dest="as_identity", default=argparse.SUPPRESS,
            metavar="cc:<uuid>|codex:<uuid>|oc:<ses_id>",
        )
        parser.add_argument(
            "--json", action="store_true", default=argparse.SUPPRESS,
            help="machine-readable output",
        )
        return parser

    buddy_action("show", "report the buddy's status without attaching")
    p_buddy_set = buddy_action(
        "set",
        "bind a buddy by name or UUID",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "A bare name or UUID that is both a Claude session and a Codex thread\n"
            "(an attached Codex thread's UUID also names its shim) is refused;\n"
            "prefix the kind. Name matching never matches the caller itself, and\n"
            "without a target the caller's own name is looked up:\n"
            "  peers.py buddy set codex:<uuid>\n"
            "  peers.py buddy set cc:<uuid>\n"
            "  peers.py buddy set codex:my-thread --uses review,brainstorm\n"
            "  peers.py buddy set"
        ),
    )
    p_buddy_set.add_argument(
        "target",
        nargs="?",
        metavar="[cc:|codex:|oc:|@]name|uuid",
        help="the peer to bind (default: the other peer sharing this session's name)",
    )
    p_buddy_set.add_argument(
        "--uses",
        metavar="a,b",
        help="advisory scope (default: all of %s)" % ", ".join(sp_constants.BUDDY_USES),
    )
    p_buddy_set.add_argument(
        "--replies",
        type=int,
        metavar="N",
        help="a finite TOTAL of replies (1..%d, default %d for a Claude "
        "session's Codex buddy) this buddy may send beyond the per-sequence "
        "cap, across sequences and shim restarts; revoked by `buddy clear` or "
        "binding another buddy" % (sp_constants.BUDDY_REPLIES_MAX, sp_constants.BUDDY_REPLIES_DEFAULT),
    )
    buddy_action("ping", "report status, attaching a Codex buddy's shim if needed")
    buddy_action("clear", "unbind the buddy")
    p_buddy.set_defaults(func=sp_buddy.cmd_buddy, buddy_cmd=None)


def _register_hooks(sub):
    p_hook = sub.add_parser("session-hook", help="Codex SessionStart entry point")
    p_hook.add_argument(
        "--auto-attach", action="store_true", help="attach the triggering session UUID"
    )
    p_hook.set_defaults(func=sp_hooks.cmd_session_hook)

    p_hook_reconcile = sub.add_parser("hook-reconcile", help=argparse.SUPPRESS)
    p_hook_reconcile.add_argument("--thread", metavar="UUID")
    p_hook_reconcile.set_defaults(func=sp_hooks.cmd_hook_reconcile)

    p_install = sub.add_parser("install-hook", help="add the SessionStart entry")
    p_install.add_argument(
        "--auto-attach",
        action="store_true",
        help="automatically expose each starting or resumed Codex thread",
    )
    p_install.set_defaults(func=sp_hooks.cmd_install_hook)


def _register_topics(sub):
    p_topic = sub.add_parser("topic", help="pull-only topic logs any peer can post to")
    tsub = p_topic.add_subparsers(dest="topic_cmd")
    p_tpost = tsub.add_parser("post", help="append one entry to a topic")
    p_tpost.add_argument("topic", metavar="TOPIC")
    tsource = p_tpost.add_mutually_exclusive_group(required=True)
    tsource.add_argument("--message", help="the entry text")
    tsource.add_argument("--message-file", metavar="PATH", help="read the entry text from PATH")
    tsource.add_argument("--json-file", metavar="PATH", help="a JSON value stored as data")
    p_tpost.add_argument("--kind", metavar="KIND", help="an opaque label for readers")
    p_tpost.add_argument(
        "--as", dest="as_identity", metavar="cc:<uuid>|codex:<uuid>|oc:<ses_id>",
        help="the posting session, when it cannot be detected",
    )
    p_tpost.add_argument("--json", action="store_true", help="machine-readable result")
    p_tpost.set_defaults(func=sp_topics.cmd_topic)
    p_ttail = tsub.add_parser("tail", help="print entries after a cursor")
    p_ttail.add_argument("topic", metavar="TOPIC")
    p_ttail.add_argument(
        "--since", type=int, metavar="SEQ",
        help="print entries after SEQ (default: the last --limit entries)",
    )
    p_ttail.add_argument(
        "--limit", type=int, default=sp_constants.TOPIC_TAIL_DEFAULT, metavar="N",
        help="at most N entries (default %d, maximum %d)"
        % (sp_constants.TOPIC_TAIL_DEFAULT, sp_constants.TOPIC_TAIL_MAX),
    )
    p_ttail.add_argument("--json", action="store_true", help="machine-readable output")
    p_ttail.set_defaults(func=sp_topics.cmd_topic)
    p_tlist = tsub.add_parser("list", help="topics with their last seq and time")
    p_tlist.add_argument("--json", action="store_true", help="machine-readable output")
    p_tlist.set_defaults(func=sp_topics.cmd_topic)
    p_topic.set_defaults(func=sp_topics.cmd_topic, topic_cmd=None)


def _register_channels(sub):
    p_chan = sub.add_parser("channel", help="named member lists with a shared history")
    csub = p_chan.add_subparsers(dest="channel_cmd")
    p_create = csub.add_parser("create", help="create a channel you own")
    p_create.add_argument("name", metavar="NAME")
    p_create.add_argument("--deliver", choices=("mentions", "all"), default="mentions")
    p_create.add_argument("--allow-buddy", action="store_true", help="explicitly admit buddies to this channel")
    p_set = csub.add_parser("set", help="change delivery mode (owner only)")
    p_set.add_argument("name", metavar="NAME")
    p_set.add_argument("--deliver", choices=("mentions", "all"), required=True)
    p_create.add_argument(
        "--member", action="append", metavar="ADDR",
        help="add a session (typed id or name); repeatable",
    )
    p_join = csub.add_parser("join", help="join a channel")
    p_join.add_argument("name", metavar="NAME")
    p_join.add_argument("--allow-buddy", action="store_true", help="explicitly opt into this shared channel as a buddy")
    p_bind = csub.add_parser("bind", help="owner binds the cwd repository's ledger to a channel")
    p_bind.add_argument("name", metavar="NAME")
    mode = p_bind.add_mutually_exclusive_group(required=True)
    mode.add_argument("--ledger", action="store_true")
    mode.add_argument("--clear-ledger", action="store_true")
    p_leave = csub.add_parser("leave", help="leave a channel")
    p_leave.add_argument("name", metavar="NAME")
    p_remove = csub.add_parser("remove", help="remove a member (owner only)")
    p_remove.add_argument("name", metavar="NAME")
    p_remove.add_argument("member", metavar="ADDR")
    p_list = csub.add_parser("list", help="channels and your role in each")
    p_unread = csub.add_parser("unread-summary", help=argparse.SUPPRESS)
    p_list.add_argument("--json", action="store_true", help="machine-readable output")
    p_members = csub.add_parser("members", help="members with liveness live/unverified/gone")
    p_members.add_argument("name", metavar="NAME")
    p_members.add_argument("--json", action="store_true", help="machine-readable output")
    p_tail = csub.add_parser("tail", help="print history entries after a cursor")
    p_tail.add_argument("name", metavar="NAME")
    p_tail.add_argument("--since", type=int, metavar="SEQ", help="print entries after SEQ")
    p_tail.add_argument("--unread", action="store_true", help="read and advance only your channel cursor")
    p_tail.add_argument(
        "--limit", type=int, default=sp_constants.TOPIC_TAIL_DEFAULT, metavar="N",
        help="at most N entries (default %d, maximum %d)"
        % (sp_constants.TOPIC_TAIL_DEFAULT, sp_constants.TOPIC_TAIL_MAX),
    )
    p_tail.add_argument("--json", action="store_true", help="machine-readable output")
    for parser in (p_create, p_set, p_join, p_bind, p_leave, p_remove, p_list, p_unread, p_members, p_tail):
        parser.set_defaults(func=sp_channels.cmd_channel)
    p_chan.set_defaults(func=sp_channels.cmd_channel, channel_cmd=None)


def _register_lifecycle_channels(sub):
    p_leave = sub.add_parser(
        "leave", help="leave every stored channel and #general (a session that is done)")
    p_leave.set_defaults(func=sp_channels.cmd_leave)
    p_handover = sub.add_parser(
        "handover",
        help="move this session's channels to a successor (after `inbox handover --to` recorded the grant)",
    )
    p_handover.add_argument(
        "--to", required=True, metavar="cc:<uuid>|codex:<uuid>|oc:<ses_id>",
        help="the successor's full typed identity (names are refused)",
    )
    p_handover.set_defaults(func=sp_channels.cmd_handover)


def _register_maintenance(sub):
    p_gc = sub.add_parser("gc", help="prune inactive bridge metadata")
    p_gc.add_argument("--days", type=float, help="retention in days (default: 7)")
    p_gc.add_argument("--dry-run", action="store_true", help="print without deleting")
    p_gc.set_defaults(func=sp_maintenance.cmd_gc)

    p_doctor = sub.add_parser("doctor", help="check the bridge end to end")
    p_doctor.set_defaults(func=sp_diagnostics.cmd_doctor)

    p_web = sub.add_parser("web", help="local dashboard (read-only; --chat adds a browser peer and sending)")
    p_web.add_argument("--port", type=int, default=None, help="TCP port on 127.0.0.1 (plain web: ephemeral; --ensure: stored, initially 8765)")
    actions = p_web.add_mutually_exclusive_group()
    actions.add_argument("--ensure", action="store_true", help="start or reuse a detached read-only dashboard at its stable URL")
    actions.add_argument("--url", action="store_true", help="print the stable read-only URL without starting a server")
    actions.add_argument("--stop", action="store_true", help="stop only the verified recorded read-only dashboard")
    actions.add_argument("--rotate-token", action="store_true", help="rotate the stopped read-only dashboard's token and print its URL")
    p_web.add_argument("--restart", action="store_true", help="with --ensure, replace verified older code at the same URL")
    p_web.add_argument("--persist-token", action="store_true", help="with --chat, use a separate saved chat token and port")
    p_web.add_argument("--managed-child", action="store_true", help=argparse.SUPPRESS)
    p_web.add_argument("--lock-fd", type=int, default=-1, help=argparse.SUPPRESS)
    p_web.add_argument(
        "--chat", action="store_true",
        help="chat mode: register a browser peer (web-<user>) and accept POST /api/send; "
             "without it the server only reads")
    p_web.set_defaults(func=sp_web.cmd_web)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 2
    try:
        return args.func(args)
    except KeyboardInterrupt:
        return 130
    except BrokenPipeError:
        return 0
