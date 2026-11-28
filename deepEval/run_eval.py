import io
import sys

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

import re

import ollama

from deepeval import evaluate
from deepeval.dataset import EvaluationDataset, Golden
from deepeval.metrics import AnswerRelevancyMetric
from deepeval.models import OllamaModel
from deepeval.test_case import LLMTestCase

TARGET_MODEL = "deepseek-r1:8b"
JUDGE_MODEL = "gemma4:latest"


def your_llm_app(input: str) -> str:
    response = ollama.chat(
        model=TARGET_MODEL,
        messages=[{"role": "user", "content": input}],
    )
    content = response["message"]["content"]
    return re.sub(r"<think>.*?</think>", "", content, flags=re.DOTALL).strip()


judge_model = OllamaModel(model=JUDGE_MODEL)

answer_relevancy_metric = AnswerRelevancyMetric(model=judge_model)

dataset = EvaluationDataset(
    goldens=[Golden(input="Who is the current president of the United States?")]
)

for golden in dataset.goldens:
    dataset.add_test_case(
        LLMTestCase(input=golden.input, actual_output=your_llm_app(golden.input))
    )

evaluate(
    test_cases=dataset.test_cases,
    metrics=[answer_relevancy_metric],
    hyperparameters={"target_model": TARGET_MODEL, "judge_model": JUDGE_MODEL},
)
