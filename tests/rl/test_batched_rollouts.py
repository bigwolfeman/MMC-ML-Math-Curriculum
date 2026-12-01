from __future__ import annotations

from olympiad_data.rl.batching import (
    BatchGenerationValue,
    BatchedPromptRequest,
    SequentialPolicyRuntimeAdapter,
    group_prompt_requests,
    run_batched_prompt_requests,
)
from olympiad_data.rl.rollout import PolicyOutput


def _request(
    request_id: str,
    *,
    runtime_id: str = "runtime-a",
    policy_id: str = "solver",
    max_tokens: int = 4,
    generation_profile: str | None = "greedy",
    temperature: float = 0.0,
):
    return BatchedPromptRequest(
        request_id=request_id,
        phase_id=f"phase-{request_id}",
        policy_id=policy_id,
        prompt=f"prompt {request_id}",
        max_tokens=max_tokens,
        runtime_id=runtime_id,
        generation_profile=generation_profile,
        generation_config={"temperature": temperature, "top_p": 1.0},
        provenance={"source_index": request_id, "recipe_id": "rl.batch.fixture"},
    )


def test_group_prompt_requests_is_deterministic_and_preserves_provenance():
    requests = (
        _request("0", policy_id="solver"),
        _request("1", policy_id="reflector"),
        _request("2", policy_id="solver"),
        _request("3", runtime_id="runtime-b", policy_id="solver"),
    )

    groups = group_prompt_requests(requests)

    assert [group.original_indices for group in groups] == [(0, 2), (1,), (3,)]
    assert [request.request_id for request in groups[0].requests] == ["0", "2"]
    assert groups[0].requests[0].provenance == {"source_index": "0", "recipe_id": "rl.batch.fixture"}
    assert groups[0].key.policy_id == "solver"
    assert groups[1].key.policy_id == "reflector"
    assert groups[2].key.runtime_id == "runtime-b"


def test_run_batched_prompt_requests_restores_original_order_and_isolates_errors():
    class TinyRuntime:
        def __init__(self):
            self.seen_batches = []

        def generate_batch(self, requests):
            self.seen_batches.append(tuple(request.request_id for request in requests))
            values = []
            for request in requests:
                if request.request_id == "bad":
                    values.append(BatchGenerationValue(error="deterministic failure for bad"))
                else:
                    values.append(
                        BatchGenerationValue(
                            output=PolicyOutput(
                                text=f"answer for {request.request_id}",
                                prompt_token_ids=(len(request.prompt),),
                                completion_token_ids=(len(request.request_id),),
                            )
                        )
                    )
            return tuple(values)

    runtime = TinyRuntime()
    requests = (
        _request("first"),
        _request("other-policy", policy_id="reflector"),
        _request("bad"),
        _request("last"),
    )

    outcomes = run_batched_prompt_requests(requests, runtime, max_batch_size=2)

    assert [outcome.original_index for outcome in outcomes] == [0, 1, 2, 3]
    assert [outcome.request.request_id for outcome in outcomes] == ["first", "other-policy", "bad", "last"]
    assert outcomes[0].output is not None
    assert outcomes[0].output.text == "answer for first"
    assert outcomes[1].output is not None
    assert outcomes[1].output.text == "answer for other-policy"
    assert outcomes[2].output is None
    assert outcomes[2].error == "deterministic failure for bad"
    assert outcomes[3].output is not None
    assert outcomes[3].output.text == "answer for last"
    assert runtime.seen_batches == [("first", "bad"), ("last",), ("other-policy",)]


def test_sequential_policy_runtime_adapter_continues_after_single_prompt_error():
    class TinySingleRuntime:
        def generate(self, *, phase_id, policy_id, prompt, max_tokens, generation_profile=None):
            del policy_id, max_tokens, generation_profile
            if phase_id == "phase-bad":
                raise RuntimeError("single prompt failed")
            return PolicyOutput(text=f"ok {prompt}")

    requests = (_request("good"), _request("bad"), _request("after"))

    outcomes = run_batched_prompt_requests(
        requests,
        SequentialPolicyRuntimeAdapter(TinySingleRuntime()),
    )

    assert [outcome.ok for outcome in outcomes] == [True, False, True]
    assert outcomes[0].output is not None
    assert outcomes[0].output.text == "ok prompt good"
    assert outcomes[1].error == "single prompt failed"
    assert outcomes[2].output is not None
    assert outcomes[2].output.text == "ok prompt after"
