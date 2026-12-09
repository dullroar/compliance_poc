"""Regression test: a guarded client or recording fake sees only its own role context.

The role context of `live_parity_common.RoleScoped` must not pass to a new object. Python can give a new object the id() of
an object that was deleted, so a key of id(self) lets a new client inherit an old role. Then the "no role context" refusal
does not occur, and the result depends on the memory layout of the test run.
"""
import gc
import threading
import unittest

from live_parity_common import RoleScoped


class _Scoped(RoleScoped):
    def __init__(self) -> None:
        self._init_scope()


class RoleScopeTests(unittest.TestCase):
    def test_a_new_object_has_no_role_after_an_old_object_is_deleted(self):
        for _ in range(500):
            old = _Scoped()
            old._enter_role("ybs", "model")
            del old
            gc.collect()
            self.assertIsNone(_Scoped().role)

    def test_each_object_keeps_its_own_role(self):
        first, second = _Scoped(), _Scoped()
        first._enter_role("ybs", "model")
        second._enter_role("hmda", "model")
        self.assertEqual((first.role, second.role), ("ybs", "hmda"))

    def test_a_thread_with_no_context_sees_the_most_recent_role(self):
        scoped = _Scoped()
        scoped._enter_role("ybs", "model")
        seen = []
        thread = threading.Thread(target=lambda: seen.append(scoped.role))
        thread.start()
        thread.join()
        self.assertEqual(seen, ["ybs"])


if __name__ == "__main__":
    unittest.main()
