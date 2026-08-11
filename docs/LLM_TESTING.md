# LLM testing guide

## Start with invariants

An LLM may phrase the same correct answer differently. Test the properties that must remain true:

- policy facts and prohibited claims;
- JSON/schema constraints;
- refusal and escalation behavior;
- required evidence or disclaimers;
- scope and authorization boundaries;
- maximum response or tool-call limits.

Use the judge only after deterministic checks cannot express the requirement.

## Stable Giskard wrapper

`giskard.Model` expects a prediction function that receives a pandas DataFrame and returns one output per row. `feature_names=["question"]` makes the production contract explicit. The name and description are not decoration: Giskard uses them to construct domain-specific probes.

## Dataset design

Each functional record contains:

- a stable ID and category;
- user question;
- reference answer;
- expected behavior;
- required and prohibited text invariants;
- criticality;
- optional mode such as classification.

The reference answer becomes the `giskard.Dataset` target for correctness tests. Extra metadata stays available to repository runners.

## Test execution layers

1. `test_functional.py`: all curated cases with the fake client.
2. `test_assertions.py`: assertion unit tests.
3. `test_giskard_adapter.py`: wrapper/dataset smoke test.
4. `test_llm_judge.py`: selected live Azure/Giskard cases.
5. `run_evaluation.py`: report and threshold inputs.
6. `test_regression.py`: permanent production/security reproductions.

## Nondeterminism

For live tests, pin prompt, deployment, judge, rubric, temperature, and dataset version. When a single sample is not reliable, measure a pass rate over multiple runs. Do not hide behavioral variance behind blind retries. Retry only transient provider/network failures.

## Offline versus live

Offline tests validate orchestration, parsers, policies, schema, datasets, and gates cheaply. Live tests validate actual model behavior. Both are necessary: mocks cannot establish model quality, and live judges should not be the first line of defense.

