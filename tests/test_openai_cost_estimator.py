"""Offline checks for budget-preflight assumptions and archived-ledger continuity."""
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from textwrap import dedent
import unittest

from scripts.openai_cost_estimator import assess
from test_openai_live_smoke import (BUDGET, MAX_REQUESTS, MODEL, PARITY_AUDITOR_INPUT_BOUND_TOKENS, PARITY_AUDITOR_REQUEST_BOUND,
                                    PARITY_INPUT_BOUND_TOKENS, PARITY_MAX_REQUESTS, PARITY_REQUEST_BOUND,
                                    PRICE_CHECKED, REQUEST_BOUND, BudgetError, Ledger)


class OpenAICostEstimatorTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'runs.jsonl'
        Ledger(self.path).start_cycle('prior')
        Ledger(self.path).end_cycle('prior', {}, 0)

    def test_preflight_reserves_for_whole_cycle_not_only_expected_requests(self):
        result = assess(MODEL, 1, self.path, PRICE_CHECKED)
        self.assertEqual(result['expected_request_bound_usd'], REQUEST_BOUND)
        self.assertEqual(result['required_cycle_reservation_usd'], MAX_REQUESTS * REQUEST_BOUND)
        self.assertTrue(result['fits'])

    def test_unresolved_prior_cycles_reduce_remaining_budget_across_restarts(self):
        ledger = Ledger(self.path)
        while True:
            result = assess(MODEL, 1, self.path, PRICE_CHECKED)
            if not result['fits']:
                break
            ledger.start_cycle('cycle-' + str(len(self.path.read_text().splitlines())))
        self.assertLess(result['remaining_before_cycle_usd'], MAX_REQUESTS * REQUEST_BOUND)
        self.assertLessEqual(result['outstanding_reservations_usd'], BUDGET)
        self.assertEqual(result['conservative_incurred_usd'], Decimal(0))

    def test_invalid_or_unverifiable_inputs_fail_closed(self):
        for model, count, path, date in (
            ('other-model', 1, self.path, PRICE_CHECKED),
            (MODEL, 0, self.path, PRICE_CHECKED),
            (MODEL, 7, self.path, PRICE_CHECKED),
            (MODEL, 1, self.path, '2000-01-01'),
            (MODEL, 1, self.path.parent / 'missing', PRICE_CHECKED),
        ):
            with self.subTest(model=model, count=count, date=date), self.assertRaises(ValueError):
                assess(model, count, path, date)

    def test_unknown_ledger_event_is_not_ignored(self):
        with self.path.open('a') as f:
            f.write('{"event":"unrecognized"}\n')
        with self.assertRaises(ValueError):
            assess(MODEL, 1, self.path, PRICE_CHECKED)


class ParityProfileTests(unittest.TestCase):
    """The registry-wide profile: more requests per cycle, each bounded at 100000 input tokens, within a per-run ceiling."""

    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'runs.jsonl'
        Ledger(self.path).start_cycle('prior')
        Ledger(self.path).end_cycle('prior', {}, 0)

    def test_the_default_profile_still_refuses_more_than_six_requests(self):
        with self.assertRaises(ValueError):
            assess(MODEL, 7, self.path, PRICE_CHECKED)
        with self.assertRaises(ValueError):
            assess(MODEL, 7, self.path, PRICE_CHECKED, 'smoke')

    def test_the_parity_profile_reports_the_new_cycle_bound(self):
        result = assess(MODEL, 56, self.path, PRICE_CHECKED, 'parity')
        self.assertEqual(result['profile'], 'parity')
        self.assertEqual(result['input_bound_tokens_per_request'], PARITY_INPUT_BOUND_TOKENS)
        full = 50 * PARITY_REQUEST_BOUND + 6 * PARITY_AUDITOR_REQUEST_BOUND          # 6 slots are for the auditor
        self.assertEqual(result['required_cycle_reservation_usd'], full)
        self.assertEqual(result['expected_request_bound_usd'], full)
        self.assertEqual(PARITY_REQUEST_BOUND, Decimal('0.0617584'))
        self.assertEqual(PARITY_AUDITOR_REQUEST_BOUND, Decimal('0.1442584'))
        self.assertEqual(result['input_bound_tokens_per_auditor_request'], 250_000)
        self.assertEqual(assess(MODEL, PARITY_MAX_REQUESTS, self.path, PRICE_CHECKED, 'parity')['required_cycle_reservation_usd'],
                         Decimal('7.6589744'))
        self.assertTrue(result['fits'])
        self.assertLessEqual(result['required_cycle_reservation_usd'], result['per_run_ceiling_usd'])

    def test_the_parity_profile_bounds_and_fail_closed_behavior(self):
        for model, count, path, date, profile in (
            ('other-model', 56, self.path, PRICE_CHECKED, 'parity'),
            (MODEL, 0, self.path, PRICE_CHECKED, 'parity'),
            (MODEL, PARITY_MAX_REQUESTS + 1, self.path, PRICE_CHECKED, 'parity'),
            (MODEL, 56, self.path, '2000-01-01', 'parity'),
            (MODEL, 56, self.path.parent / 'missing', PRICE_CHECKED, 'parity'),
            (MODEL, 56, self.path, PRICE_CHECKED, 'unknown'),
        ):
            with self.subTest(model=model, count=count, date=date, profile=profile), self.assertRaises(ValueError):
                assess(model, count, path, date, profile)
        self.assertTrue(assess(MODEL, PARITY_MAX_REQUESTS, self.path, PRICE_CHECKED, 'parity')['required_cycle_reservation_usd'] > 0)

    def test_the_per_run_ceiling_and_the_cumulative_budget_both_gate_fits(self):
        self.assertFalse(assess(MODEL, PARITY_MAX_REQUESTS, self.path, PRICE_CHECKED, 'parity')['fits'] and PARITY_MAX_REQUESTS * PARITY_REQUEST_BOUND > 8)
        ledger = Ledger(self.path)
        n = 0
        while assess(MODEL, 56, self.path, PRICE_CHECKED, 'parity')['fits']:
            n += 1
            ledger.start_cycle(f'parity-{n}', 56, PARITY_REQUEST_BOUND, PARITY_INPUT_BOUND_TOKENS)
        result = assess(MODEL, 56, self.path, PRICE_CHECKED, 'parity')
        self.assertLess(result['remaining_before_cycle_usd'], result['required_cycle_reservation_usd'])
        self.assertLessEqual(result['outstanding_reservations_usd'], BUDGET)

    def test_a_cycle_that_released_slots_returns_them_to_the_budget(self):
        Ledger(self.path).start_cycle('p', 56, PARITY_REQUEST_BOUND, PARITY_INPUT_BOUND_TOKENS)
        held = assess(MODEL, 56, self.path, PRICE_CHECKED, 'parity')['outstanding_reservations_usd']
        self.assertEqual(held, 56 * PARITY_REQUEST_BOUND)
        Ledger(self.path).end_cycle('p', {}, 0)
        self.assertEqual(assess(MODEL, 56, self.path, PRICE_CHECKED, 'parity')['outstanding_reservations_usd'], 0)

    def start_mixed(self, cycle_id, requests=3, large=1):
        Ledger(self.path).start_cycle(cycle_id, requests, PARITY_REQUEST_BOUND, PARITY_INPUT_BOUND_TOKENS, large_requests=large,
                                      large_request_bound=PARITY_AUDITOR_REQUEST_BOUND,
                                      large_input_bound_tokens=PARITY_AUDITOR_INPUT_BOUND_TOKENS)

    def held(self):
        return assess(MODEL, 1, self.path, PRICE_CHECKED, 'parity')['outstanding_reservations_usd']

    def test_a_cycle_holds_each_auditor_slot_at_the_auditor_bound(self):
        ledger = Ledger(self.path)
        self.start_mixed('mixed')
        total = 2 * PARITY_REQUEST_BOUND + PARITY_AUDITOR_REQUEST_BOUND
        self.assertEqual(self.held(), total)
        ledger.start_request('mixed', 'model', 'auditor', PARITY_AUDITOR_INPUT_BOUND_TOKENS)
        ledger.start_request('mixed', 'model', 'ybs', PARITY_INPUT_BOUND_TOKENS)
        self.assertEqual(self.held(), total)                                    # a started request with no charge stays held
        with self.assertRaises(BudgetError):                                    # the one auditor slot is used
            ledger.start_request('mixed', 'seeded', 'auditor', 1)
        ledger.start_request('mixed', 'seeded', 'ybs', 1)
        with self.assertRaises(BudgetError):                                    # no slot is left
            ledger.start_request('mixed', 'seeded', 'ybs', 1)
        ledger.end_cycle('mixed', {}, 0)
        self.assertEqual(self.held(), total)

    def test_the_end_of_a_cycle_releases_an_unused_auditor_slot(self):
        ledger = Ledger(self.path)
        self.start_mixed('mixed')
        ledger.start_request('mixed', 'model', 'ybs', 1)
        ledger.end_cycle('mixed', {}, 0)
        self.assertEqual(self.held(), PARITY_REQUEST_BOUND)

    def test_an_input_over_the_bound_of_its_slot_is_not_reserved(self):
        ledger = Ledger(self.path)
        self.start_mixed('mixed')
        for role, size in (('auditor', PARITY_AUDITOR_INPUT_BOUND_TOKENS + 1), ('ybs', PARITY_INPUT_BOUND_TOKENS + 1)):
            with self.subTest(role=role), self.assertRaises(BudgetError):
                ledger.start_request('mixed', 'model', role, size)
        ledger.start_cycle('plain', 3, PARITY_REQUEST_BOUND, PARITY_INPUT_BOUND_TOKENS)
        with self.assertRaises(BudgetError):                                    # a cycle with no auditor slot keeps one bound
            ledger.start_request('plain', 'model', 'auditor', PARITY_INPUT_BOUND_TOKENS + 1)

    def test_auditor_slot_bounds_fail_closed(self):
        for large, bound, tokens in ((7, PARITY_AUDITOR_REQUEST_BOUND, PARITY_AUDITOR_INPUT_BOUND_TOKENS),
                                     (1, PARITY_REQUEST_BOUND / 2, PARITY_AUDITOR_INPUT_BOUND_TOKENS),
                                     (1, PARITY_AUDITOR_REQUEST_BOUND, PARITY_AUDITOR_INPUT_BOUND_TOKENS + 1),
                                     (1, None, PARITY_AUDITOR_INPUT_BOUND_TOKENS)):
            with self.subTest(large=large, bound=bound, tokens=tokens), self.assertRaises(BudgetError):
                Ledger(self.path).start_cycle('bad', 10, PARITY_REQUEST_BOUND, PARITY_INPUT_BOUND_TOKENS, large_requests=large,
                                              large_request_bound=bound, large_input_bound_tokens=tokens)
        self.assertEqual(self.held(), 0)

    def run_cli(self, requests, as_of=PRICE_CHECKED):
        # Exercise the real CLI parser and budget logic with offline inputs.
        program = dedent("""
            from datetime import datetime
            from pathlib import Path
            import sys
            from unittest.mock import patch

            from scripts import openai_cost_estimator as estimator

            ledger, as_of, *args = sys.argv[1:]
            sys.argv = ["scripts/openai_cost_estimator.py", *args]
            with patch.object(estimator, "LEDGER", Path(ledger)), patch.object(estimator, "datetime") as clock:
                clock.now.return_value = datetime.fromisoformat(as_of)
                raise SystemExit(estimator.main())
        """)
        root = Path(__file__).resolve().parents[1]
        return subprocess.run(
            [sys.executable, "-c", program, str(self.path), as_of,
             "--model", MODEL, "--requests", str(requests)],
            cwd=root, capture_output=True, text=True, timeout=120,
        )

    def test_the_command_line_picks_parity_only_above_the_smoke_maximum(self):
        done = self.run_cli(56)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn('profile: parity', done.stdout)
        small = self.run_cli(3)
        self.assertEqual(small.returncode, 0, small.stderr)
        self.assertNotIn('profile:', small.stdout)
        too_many = self.run_cli(PARITY_MAX_REQUESTS + 1)
        self.assertEqual(too_many.returncode, 1)
        self.assertIn('requests per cycle', too_many.stderr)

    def test_the_command_line_rejects_stale_pricing(self):
        stale = (date.fromisoformat(PRICE_CHECKED) + timedelta(days=1)).isoformat()
        result = self.run_cli(56, as_of=stale)
        self.assertEqual(result.returncode, 1)
        self.assertIn('Pricing verification is stale', result.stderr)
        self.assertEqual(result.stdout, '')


if __name__ == '__main__':
    unittest.main()
