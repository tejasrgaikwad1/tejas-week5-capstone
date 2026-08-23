# MP1 · Prompt Lab write-up

## Which strategy won?

The few-shot strategy was the strongest overall. It achieved a mean deterministic accuracy of **3.00/3**, a **100%** JSON parse rate, and a **4.0/4** average LLM-judge score. Its median latency was **1.98 seconds**, which was also faster than chain-of-thought prompting. Structured prompting was marginally faster at 1.939 seconds, but its accuracy and judge score were both slightly lower (2.90/3 and 3.9/4). For this small extraction task, few-shot prompting gave the best balance of correctness, reliable formatting, and response time.

## What surprised me?

The biggest surprise was that the performance differences were small and that the errors were mainly formatting-related rather than factual. For example, some strategies returned `Wonka Confectionery Ltd.` with a final period, while the golden answer used `Wonka Confectionery Ltd` without one. The deterministic scorer counted that as an incorrect company field even though the extraction was semantically correct. Chain-of-thought also did not improve accuracy: it scored 2.90/3, the same as structured prompting, but had the slowest median latency at 3.047 seconds. All four strategies achieved a 100% parse rate, including chain-of-thought, because the parser successfully located JSON inside explanatory text.

## Strategy for my capstone

For my capstone, I would start with a structured few-shot prompt. This experiment shows that examples make the model's output more accurate, while an explicit schema and missing-value rule help keep output predictable. I would also add output normalisation for harmless punctuation differences before evaluating results, because exact string matching can otherwise understate answer quality.

## What I would try next

With another day, I would test a combined structured-plus-few-shot prompt against the current few-shot winner. I would expand the golden set with more ambiguous wording, missing fields, spelling variants, and different company-name punctuation. I would also report field-level accuracy separately, so I could see whether errors are concentrated in company names, job roles, or years of experience rather than relying only on the aggregate score.
