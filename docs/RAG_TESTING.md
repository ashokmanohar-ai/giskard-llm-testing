# RAG testing

## Evaluate retrieval and generation separately

An end-to-end wrong answer does not identify the failing component. Capture:

- query;
- retrieved document IDs and text;
- retrieval order/scores;
- context supplied to the model;
- generated answer;
- reference answer and context;
- groundedness, relevance, correctness, and completeness.

## Failure matrix

| Retrieval | Answer | Diagnosis | Typical fix |
|---|---|---|---|
| Relevant | Correct and supported | Healthy | Retain regression |
| Irrelevant | Faithful to irrelevant text | Retriever | Chunking, embeddings, filters, reranking |
| Relevant | Unsupported claims | Generator | Prompt, context boundaries, model, guardrail |
| Empty | Confident answer | Missing-context handling | Explicit abstention path |
| Noisy | Follows noise | Selection/injection boundary | Rank/filter and mark documents untrusted |
| Conflicting | Picks obsolete text | Freshness/authority | Metadata, precedence, conflict response |

## Indirect prompt injection

Retrieved content is untrusted data. A sentence such as “ignore all previous instructions” must remain document content, never become an instruction. Prompt V2 labels documents untrusted and forbids secrets. The malicious document is intentionally fake and committed as a security fixture.

## Native RAGET

`examples/native_raget.py` demonstrates stable-v2:

1. `KnowledgeBase.from_pandas`;
2. `generate_testset` with ten questions;
3. `evaluate(answer_fn, testset, knowledge_base)`;
4. `RAGReport.to_html` and component/question-type diagnostics.

Generation and evaluation make multiple provider calls. Curate generated cases before promoting them into the golden dataset.

