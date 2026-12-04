"""Forward guard: a Codex turn's direct `send` to the session its shim already forwards the answer to is refused."""

import types
from unittest import mock

from peer_tests.support import *  # noqa: F401,F403
from session_peers import journal as sp_journal, messaging as sp_messaging, protocol as sp_protocol


class ForwardGuardBase(Base):
    def setUp(self):
        super().setUp()
        self.sid = new_uuid()
        self.listener, _rec = self.add_listener(name="cc-main", session_id=self.sid)
        self.tid, self.rollout = self.one_thread()
        # The shim's checkpoint is deliberately stale (cursor 0): the guard must
        # read forward from it rather than trust it.
        sp_runtime.write_json_atomic(
            sp_storage.thread_state_path(self.tid),
            {"thread_id": self.tid, "name": "codex-uzi", "tail": {"cursor": 0}},
        )
        self.hold_pidfile(self.tid)
        os.environ["CODEX_THREAD_ID"] = self.tid

    def open_turn(self, sid=None, reply=None, turn_id="t1"):
        tag = sp_protocol.build_tag("cc-main", sid or self.sid, reply or self.listener.path, "m-1")
        append(self.rollout, ev("task_started", turn_id=turn_id), user_item(tag + "\nplease review"))

    def end_turn(self, kind="task_complete", turn_id="t1"):
        fields = {"last_agent_message": "APPROVE"} if kind == "task_complete" else {}
        append(self.rollout, ev(kind, turn_id=turn_id, **fields))

    def send(self, *extra, to="cc:cc-main"):
        return self.cli("send", "--to", to, "--message", "APPROVE", *extra)

    def delivered(self, listener=None):
        time.sleep(0.2)
        return (listener or self.listener).of_type("user")

    def assert_refused(self, rc, err):
        self.assertEqual(rc, 3)
        self.assertIn("refused: cc-main asked this turn", err)
        self.assertIn("--after-forward-failure", err)
        self.assertEqual(self.delivered(), [])


class TestRefused(ForwardGuardBase):
    def test_a_direct_copy_to_the_requester_of_the_open_turn_is_refused(self):
        self.open_turn()
        rc, _out, err = self.send()
        self.assert_refused(rc, err)

    def test_a_refused_record_send_leaves_no_journal_entry(self):
        self.open_turn()
        rc, _out, err = self.send("--record")
        self.assert_refused(rc, err)
        self.assertEqual(sp_journal.read_only_view()["entries"], [])

    def test_the_buddy_alias_is_refused_after_it_resolves_to_the_requester(self):
        self.open_turn()

        def expand(args, attr, purpose):
            setattr(args, attr, "cc:" + self.sid)
            return None

        with mock.patch.object(sp_messaging, "_expand_buddy_arg", expand), \
                mock.patch.object(sp_messaging, "_buddy_channel_route") as route:
            rc, _out, err = self.send(to="buddy")
        self.assert_refused(rc, err)
        route.assert_not_called()


class TestAllowed(ForwardGuardBase):
    def assert_sent(self, rc, err, listener=None):
        self.assertEqual(rc, 0, err)
        self.assertEqual(len(wait_for(lambda: (listener or self.listener).of_type("user"))), 1)

    def test_the_override_sends_after_a_forwarding_failure(self):
        self.open_turn()
        rc, _out, err = self.send("--after-forward-failure")
        self.assert_sent(rc, err)

    def test_a_completed_turn_forwards_nothing_so_the_send_goes_out(self):
        self.open_turn()
        self.end_turn()
        rc, _out, err = self.send()
        self.assert_sent(rc, err)

    def test_an_aborted_turn_forwards_nothing_so_the_send_goes_out(self):
        self.open_turn()
        self.end_turn("turn_aborted")
        rc, _out, err = self.send()
        self.assert_sent(rc, err)

    def test_without_a_live_shim_nothing_is_forwarded(self):
        self.open_turn()
        for fh in self._held_pidfiles:
            fh.close()
        self._held_pidfiles.clear()
        rc, _out, err = self.send()
        self.assert_sent(rc, err)

    def test_a_tag_whose_session_id_does_not_match_its_socket_is_not_forwarded(self):
        self.open_turn(sid=new_uuid())
        rc, _out, err = self.send()
        self.assert_sent(rc, err)

    def test_another_recipient_is_not_the_requester(self):
        other, _rec = self.add_listener(name="cc-other", session_id=new_uuid(), pid=os.getppid())
        self.open_turn()
        rc, _out, err = self.send(to="cc:cc-other")
        self.assert_sent(rc, err, listener=other)

    def test_a_typed_turn_with_no_tag_is_not_forwarded(self):
        append(self.rollout, ev("task_started", turn_id="t1"), user_item("a typed prompt"))
        rc, _out, err = self.send()
        self.assert_sent(rc, err)

    def test_a_missing_checkpoint_keeps_the_send(self):
        self.open_turn()
        sp_runtime.write_json_atomic(sp_storage.thread_state_path(self.tid), {"thread_id": self.tid})
        rc, _out, err = self.send()
        self.assert_sent(rc, err)


def grown(st, by=64):
    """A stat snapshot of the same file after an append (os.stat_result(list(st)) would drop st_mtime_ns)."""
    return types.SimpleNamespace(st_size=st.st_size + by, st_mtime_ns=st.st_mtime_ns,
                                 st_ino=st.st_ino, st_dev=st.st_dev)


class TestSavedCheckpoint(ForwardGuardBase):
    """The checkpoint already holds the tagged open turn; only a verified read to EOF may use it."""

    def save_open_turn(self):
        self.open_turn()
        tag = sp_protocol.build_tag("cc-main", self.sid, self.listener.path, "m-1")
        tag_dict, _body = sp_protocol.parse_tag(tag + "\nplease review")
        sp_runtime.write_json_atomic(
            sp_storage.thread_state_path(self.tid),
            {"thread_id": self.tid, "name": "codex-uzi", "tail": {
                "cursor": os.path.getsize(self.rollout), "open_turn": "t1",
                "pending": {"t1": {"tag": tag_dict, "text": "please review"}}, "last_boundary": "started"}},
        )

    def assert_sent(self, rc, err):
        self.assertEqual(rc, 0, err)
        self.assertEqual(len(wait_for(lambda: self.listener.of_type("user"))), 1)

    def test_a_current_checkpoint_with_an_intact_rollout_is_refused(self):
        self.save_open_turn()
        rc, _out, err = self.send()
        self.assert_refused(rc, err)

    def test_a_missing_rollout_keeps_the_send(self):
        self.save_open_turn()
        os.unlink(self.rollout)
        rc, _out, err = self.send()
        self.assert_sent(rc, err)

    def test_a_truncated_rollout_keeps_the_send(self):
        self.save_open_turn()
        with open(self.rollout, "r+b") as fh:
            fh.truncate(10)
        rc, _out, err = self.send()
        self.assert_sent(rc, err)

    def test_a_partial_trailing_line_keeps_the_send(self):
        self.save_open_turn()
        with open(self.rollout, "ab") as fh:
            fh.write(b'{"type": "event_msg", "payload": {"type": "task_comp')
        rc, _out, err = self.send()
        self.assert_sent(rc, err)

    def test_an_over_budget_catch_up_keeps_the_send(self):
        self.save_open_turn()
        append(self.rollout, assistant_item("x" * 64))
        from session_peers import forward_guard as sp_forward_guard

        with mock.patch.object(sp_forward_guard, "MAX_CATCHUP_BYTES", 16):
            rc, _out, err = self.send()
        self.assert_sent(rc, err)

    def test_growth_during_the_read_keeps_the_send(self):
        self.save_open_turn()
        from session_peers import forward_guard as sp_forward_guard

        real = os.fstat
        calls = []

        def fstat(fd):
            st = real(fd)
            calls.append(fd)
            if len(calls) == 2:  # the after-read snapshot sees an appended line
                return grown(st)  # the after-read snapshot sees an appended line
            return st

        with mock.patch.object(sp_forward_guard.os, "fstat", side_effect=fstat):
            rc, _out, err = self.send()
        self.assert_sent(rc, err)

    def test_a_rollout_removed_after_the_read_keeps_the_send(self):
        self.save_open_turn()
        from session_peers import forward_guard as sp_forward_guard

        real_stat = os.stat

        def stat(path, *args, **kwargs):
            if str(path) == str(self.rollout):
                raise FileNotFoundError(path)
            return real_stat(path, *args, **kwargs)

        with mock.patch.object(sp_forward_guard.os, "stat", side_effect=stat):
            rc, _out, err = self.send()
        self.assert_sent(rc, err)

    def test_growth_seen_only_by_the_final_path_stat_keeps_the_send(self):
        self.save_open_turn()
        from session_peers import forward_guard as sp_forward_guard

        real_stat = os.stat

        def stat(path, *args, **kwargs):
            st = real_stat(path, *args, **kwargs)
            if str(path) == str(self.rollout):
                return grown(st)  # an append after the second fstat
            return st

        with mock.patch.object(sp_forward_guard.os, "stat", side_effect=stat):
            rc, _out, err = self.send()
        self.assert_sent(rc, err)

    def test_unchanged_snapshots_through_the_same_patches_are_still_refused(self):
        """Control: the stat patches above change only the size, so an unchanged copy must refuse."""
        self.save_open_turn()
        from session_peers import forward_guard as sp_forward_guard

        real_fstat, real_stat = os.fstat, os.stat

        ino = os.stat(self.rollout).st_ino

        def same(st):
            return grown(st, by=0) if st.st_ino == ino else st

        with mock.patch.object(sp_forward_guard.os, "fstat", side_effect=lambda fd: same(real_fstat(fd))), \
                mock.patch.object(sp_forward_guard.os, "stat",
                                  side_effect=lambda path, *a, **k: same(real_stat(path, *a, **k))):
            rc, _out, err = self.send()
        self.assert_refused(rc, err)
