# Compare numerical results across machines

Use a clone and the [guide setup](guide.md#reproduce-the-example) to cache the base preset. No real conversations or cledger installation are required. From the checkout run the CPU check twice, then optionally repeat with a supported accelerator.

```sh
python conformance.py
python conformance.py --device mps
python conformance.py --device cuda
```

Choose MPS for Apple Metal or the CUDA device for a compatible NVIDIA or PyTorch ROCm build. Only the forward pass moves to the selected device. Loss reduction stays on CPU in FP64. These are diagnostic runs, separate from leaderboard submissions. They require no scheduled work and upload nothing.

The [reference](../fixtures/conformance.json) stores synthetic FP32 eager model results. Each case must match the hash of serialized IDs and human mask, and the count of target losses. Differences are measured in bits as candidate minus reference. Mean absolute and maximum absolute errors catch differences that cancel in the signed mean. A successful run reports differences without certifying compatibility.

Initial macOS arm64 smoke test with SmolLM2-135M and PyTorch 2.13.0

| Case | Targets | CPU repeat max absolute error | MPS max absolute error |
| --- | ---: | ---: | ---: |
| Dialogue | 19 | 0 | 0.00003330 |
| Whitespace and Unicode | 19 | 0 | 0.00003359 |
| Truncated context | 8 | 0 | 0.00003197 |

This tiny fixture checks plumbing. It cannot establish ranking tolerances. Expand the corpus, repeat runs and compare rank stability before grouping environments. Keep different weights and quantizations separate. The independent prefix test in test_score.py checks alignment on the short dialogue.

### Contribute a result

We particularly need an 8 GB M1 Air, Windows and Linux x86 CPUs, NVIDIA CUDA and AMD ROCm. Use the numerical conformance issue template, review the JSON and include hardware model and driver version manually. No machine access or personal transcript is needed. MLX, llama.cpp and live vLLM require separate adapters before results can be compared here.

### Maintaining the suite

`python conformance.py --emit-reference` emits a CPU baseline to stdout. Compare it in a temporary file before proposing a reviewed reference change. Never replace the reference to make a discrepancy disappear. Preserve the old version when changing evaluator or protocol.

Related tools include [llama.cpp perplexity and KL comparison](https://github.com/ggml-org/llama.cpp/blob/master/tools/perplexity/README.md) and [vLLM model comparison utilities](https://github.com/vllm-project/vllm/blob/main/tests/models/utils.py). This suite additionally checks the exact serialized conversations, human mask, context window and per-target bit losses used here.
