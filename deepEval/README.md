# deepEval

LLM evaluation experiments using [DeepEval](https://docs.confident-ai.com/) with local [Ollama](https://ollama.com/) models.

## Contents

- `run_eval.py` — Evaluates a local Ollama chat function (`deepseek-r1:8b`) using `AnswerRelevancyMetric` with `gemma4:latest` as the judge model.
- `python.py` — Evaluates tool-call argument correctness (`ArgumentCorrectnessMetric`) on sample `ToolCall` test cases using `gemma4:latest` as the judge model.
- `archieve/` — Archived evaluation script iterations.

## Setup & Usage

1. Activate the virtual environment and ensure Ollama is running locally with the required models (`deepseek-r1:8b`, `gemma4:latest`).
2. Run an evaluation:

```powershell
.venv\Scripts\python.exe run_eval.py
```
