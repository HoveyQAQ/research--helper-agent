import unittest

from research_agent.safety import ExecutionGate


class ExecutionGateTests(unittest.TestCase):
    def test_blocks_training_command_without_explicit_approval(self):
        gate = ExecutionGate(approved=False)

        decision = gate.evaluate("python train.py --epochs 200")

        self.assertFalse(decision.allowed)
        self.assertIn("requires --approve-run", decision.reason)

    def test_allows_read_only_command_without_approval(self):
        gate = ExecutionGate(approved=False)

        decision = gate.evaluate("python scripts/inspect_repo.py")

        self.assertTrue(decision.allowed)
        self.assertIn("read-only", decision.reason)


if __name__ == "__main__":
    unittest.main()
