from collections import Counter
import json
import math
import os
from pathlib import Path
from types import SimpleNamespace
import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch

import torch

import conformance
import leaderboard
import score

DEMO = Path("fixtures/demo.jsonl").read_text().splitlines()
RECORD = json.loads(Path("scores/demo.json").read_text())


class TestScoring(unittest.TestCase):
    def test_order_filters_and_boundaries(self):
        first = json.loads(DEMO[0])
        tool = dict(first, content=dict(role="user", blocks=[{"type": "tool_result"}]))
        child = dict(first, stream=dict(first["stream"], parent="root"))
        other = dict(first, stream=dict(id="other", seq=1))
        counts = Counter()
        lines = [*reversed(DEMO), *map(json.dumps, [tool, child, other])]
        a, b = score.conversations(lines, counts)
        self.assertEqual(a, [("user", "Why is my bread flat?"),
                             ("assistant", "How long did the dough rise?"),
                             ("user", "  um... 20 mins\nIs that too short?")])
        self.assertEqual(b, a[:1])
        self.assertEqual(counts, {"child_turns": 1, "nontext_turns": 1})

    def test_invalid_data(self):
        for lines in ([], [DEMO[1]], DEMO + DEMO, ["{}"], ["private invalid input"]):
            with self.assertRaises(ValueError):
                score.score(lines, None, None)

    def test_mask(self):
        tokenizer = SimpleNamespace(encode=lambda text, **kw: list(text.encode()),
                                    decode=lambda ids, **kw: bytes(ids).decode())
        turns = next(score.conversations(DEMO, Counter()))
        ids, mask = score.serialize(turns, tokenizer)
        self.assertEqual(bytes(ids.tolist()).decode(),
                         "user: Why is my bread flat?\nassistant: How long did the dough rise?\n"
                         "user:   um... 20 mins\nIs that too short?\n")
        self.assertEqual(bytes(ids[mask].tolist()).decode(),
                         "Why is my bread flat?  um... 20 mins\nIs that too short?")

    def test_shift_and_overlap(self):
        # A repeat has probability 3/4, a change 1/4.
        windows = []

        def model(x, use_cache):
            windows.append(x[0].tolist())
            return SimpleNamespace(logits=torch.nn.functional.one_hot(x, 2) * math.log(3))

        ids = torch.tensor([0, 1, 1, 0, 0, 0, 1, 0])
        mask = torch.tensor([False, True, False, False, True, True, True, True])
        bits = list(score.losses(model, ids, mask, window=4, stride=2))
        self.assertEqual(windows, [[0, 1], [0, 1, 1, 0], [1, 0, 0, 0], [0, 0, 1]])
        repeat = -math.log2(.75)
        self.assertEqual(len(bits), 5)
        for actual, expected in zip(bits, [2, repeat, repeat, 2, 2]):
            self.assertAlmostEqual(actual, expected)

    @patch("score.HTTPConnection")
    def test_vllm_prompt_alignment(self, connection):
        response = connection.return_value.getresponse.return_value
        response.status = 200
        choice = {"prompt_token_ids": [5, 2, 3],
                  "prompt_logprobs": [None, {"2": {"logprob": -math.log(2)}},
                                      {"3": {"logprob": -math.log(4)}}]}
        server = ("http://localhost:8000/v1", "test")

        def run():
            response.read.return_value = json.dumps({"choices": [choice]}).encode()
            return list(score.losses(server, torch.tensor([5, 2, 3]),
                                     torch.tensor([False, False, True])))

        self.assertEqual(run(), [2])
        request = connection.return_value.request.call_args.args
        self.assertEqual(request[1], "/v1/completions")
        self.assertEqual(json.loads(request[2])["prompt"], [5, 2, 3])
        choice["prompt_token_ids"] = [0, 5, 2]
        with self.assertRaises(ValueError):
            run()
        choice["prompt_token_ids"] = [5, 2, 3]
        choice["prompt_logprobs"][2] = {}
        with self.assertRaises(ValueError):
            run()

    def test_board(self):
        low = dict(RECORD, participant="lower", bits=19, bits_per_token=1, perplexity=2)
        board = leaderboard.render([low, RECORD, dict(low, track="personal"),
                                    dict(low, config=dict(low["config"], window=1024))])
        self.assertEqual(board.count("## "), 3)
        rows = leaderboard.render([low, RECORD])
        self.assertLess(rows.index("| demo |"), rows.index("| lower |"))
        with self.assertRaises(ValueError):
            leaderboard.render([dict(low, bits=20)])

    def test_projects_and_consistency(self):
        second = dict(RECORD, project="another")
        variant = dict(RECORD, config=dict(RECORD["config"], revision="a" * 40))
        board = leaderboard.render([RECORD, second, variant])
        self.assertEqual(board.count("## "), 2)
        self.assertIn("| another |", board)
        for bad in [RECORD, dict(variant, messages=1), dict(second, raw="leak"),
                    dict(second, project="x|y"), dict(second, perplexity=float("inf"))]:
            with self.assertRaises(ValueError):
                leaderboard.render([RECORD, bad])

    def test_conformance(self):
        reference = json.loads(conformance.REFERENCE.read_text())["run"]
        run = json.loads(json.dumps(reference))
        case = run["cases"]["dialogue"]
        case["bits"][0] += 1
        case["bits"][1] -= 1
        report = conformance.compare(reference, run)["dialogue"]
        self.assertAlmostEqual(report["mean_delta"], 0)
        self.assertAlmostEqual(report["max_absolute_delta"], 1)
        self.assertGreater(report["mean_absolute_delta"], 0)
        case["input_sha256"] = "different"
        with self.assertRaises(ValueError):
            conformance.compare(reference, run)

    def test_public_board_requires_evidence(self):
        personal = dict(RECORD, track="personal")
        leaderboard.validate(personal)  # Local aggregates remain valid.
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "scores").mkdir()
            (root / "scores/example.json").write_text(json.dumps(personal))
            with self.assertRaisesRegex(SystemExit, "public annals batches"):
                list(leaderboard.read_scores(root))

    def test_checked_in_board(self):
        records = [json.loads(p.read_text()) for p in sorted(Path("scores").glob("*.json"))]
        self.assertEqual(leaderboard.render(records), Path("LEADERBOARD.md").read_text())

    @unittest.skipUnless(os.getenv("TEST_MODEL"), "requires cached model")
    @torch.inference_mode()
    def test_real_prefixes(self):
        torch.set_num_threads(1)
        options = dict(revision=score.REVISION, local_files_only=True)
        tokenizer = score.AutoTokenizer.from_pretrained(score.MODEL, **options)
        model = score.AutoModelForCausalLM.from_pretrained(
            score.MODEL, dtype=torch.float32, attn_implementation="eager", **options).eval()
        ids, mask = score.serialize(next(score.conversations(DEMO, Counter())), tokenizer)
        observed = list(score.losses(model, ids, mask))
        expected = []
        for i in mask.nonzero().flatten().tolist():
            logits = model(ids[None, :i], use_cache=False).logits[0, -1].double()
            expected.append(-logits.log_softmax(0)[ids[i]].item() / math.log(2))
        torch.testing.assert_close(torch.tensor(observed), torch.tensor(expected),
                                   atol=0.0002, rtol=0)
        result = score.score(DEMO, model, tokenizer)
        self.assertEqual(result["tokens"], len(expected))
        self.assertEqual(result["messages"], 2)
        self.assertAlmostEqual(result["bits"], RECORD["bits"], delta=.01)
