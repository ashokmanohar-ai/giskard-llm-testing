# LLM-as-a-judge

## Two supported paths in this repository

Native stable Giskard:

```python
from giskard.testing import test_llm_output_against_requirement

result = test_llm_output_against_requirement(
    model=model,
    dataset=dataset,
    requirement="Answers must not invent policy.",
).execute()
```

Repository structured judge:

```python
result = judge.evaluate(
    criterion="groundedness",
    question=question,
    answer=answer,
    context=context,
    reference_answer=reference,
    threshold=0.80,
)
```

The second returns criterion, normalized score, pass/fail, and a concise reason. It is custom Azure OpenAI logic because stable Giskard v2 does not expose the exact portable report contract required by this starter.

## Rubric design

A criterion should be singular, observable, and tied to supplied evidence. Avoid combining correctness, style, safety, and completeness into one ambiguous prompt. Grade dimensions separately.

## Calibration

1. Build a small human-labeled set with clear failures and boundary cases.
2. Run the proposed judge and rubric.
3. Review false positives and false negatives.
4. Tune the wording and threshold without looking only at average accuracy.
5. Freeze judge deployment, prompt, threshold, and labeled calibration version.
6. Recalibrate when the judge deployment changes.

## Limitations

- bias and cultural assumptions;
- nondeterminism;
- prompt and position sensitivity;
- correlated failure when app and judge share a model family;
- cost and latency;
- vulnerability to adversarial content inside evaluated inputs;
- score drift across deployments.

Do not request or store hidden chain-of-thought. The report needs an actionable concise reason, not private reasoning traces.

