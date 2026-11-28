# --- Standard library imports ---
import io   # lets us build our own text stream wrapper around raw bytes (used below for the Windows fix)
import sys  # gives access to the running process: stdout/stderr streams, platform name, etc.

# Windows' legacy console codepage (cp1252) can't encode the unicode
# characters (e.g. "✨") that deepeval/rich print, causing a crash.
# Force UTF-8 on stdout/stderr before anything else writes to them.
#
# sys.platform is a string identifying the OS Python is running on
# ("win32" for Windows, "linux", "darwin" for macOS, etc). We only need
# this fix on Windows, so we gate it behind this check.
if sys.platform == "win32":
    # sys.stdout is normally a text stream that encodes characters using
    # the OS's default codepage before printing them. On Windows that
    # default is often "cp1252", which has no representation for emoji
    # or many other unicode symbols and raises UnicodeEncodeError.
    #
    # sys.stdout.buffer is the underlying *raw bytes* stream beneath that
    # text wrapper. io.TextIOWrapper(...) builds a NEW text layer on top
    # of those raw bytes, but this time telling it to use "utf-8" (which
    # can represent virtually every character) instead of the OS default.
    # errors="replace" means: if some byte still can't be shown, print a
    # placeholder character instead of crashing the whole program.
    #
    # We then reassign sys.stdout/sys.stderr to these new UTF-8-aware
    # wrappers so every print() and every library that writes to the
    # console (like deepeval's progress bars) goes through them.
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# --- deepeval imports ---
# These come AFTER the UTF-8 fix above on purpose: some of deepeval's
# own modules print unicode text as soon as they're imported, so we
# need the console fixed before we import them.

# evaluate() is the main function that runs your test cases through the
# metrics you chose and prints/reports a pass/fail score for each one.
from deepeval import evaluate

# EvaluationDataset holds a collection of test inputs to run.
# Golden is a single "expected" input (optionally with an expected
# output) that you want your app to be evaluated against.
from deepeval.dataset import EvaluationDataset, Golden

# AnswerRelevancyMetric is a pre-built scoring rule: it asks an LLM
# ("the judge") to check whether your app's answer actually addresses
# the question that was asked, and produces a 0-1 relevancy score.
from deepeval.metrics import AnswerRelevancyMetric

# OllamaModel lets deepeval use a model running locally via Ollama
# (http://localhost:11434) as the "judge" LLM, instead of a paid API
# like OpenAI. This avoids needing an OpenAI API key/credits.
from deepeval.models import OllamaModel

# LLMTestCase bundles one real run of your app together for grading:
# the input you gave it, and the actual_output it produced.
from deepeval.test_case import LLMTestCase


# This function stands in for "your actual LLM application" - in a real
# project this would call your chatbot, RAG pipeline, agent, etc. and
# return its answer. Here it's hardcoded so the example is self-contained.
def your_llm_app(input: str) -> str:
    return "Joe Biden is the current president of the United States."


# Create the "judge" model that will grade answers: a local Ollama
# instance running the gemma4 model. Because this runs on your own
# machine, it doesn't need an API key and has no usage cost.
# Use a local Ollama model as the judge instead of OpenAI (no API credits needed).
judge_model = OllamaModel(model="gemma4:latest")

# Create the actual metric object. Passing model=judge_model tells
# AnswerRelevancyMetric to use our local Ollama model (instead of its
# default, which would be OpenAI) whenever it needs to ask the LLM
# judge a question about relevancy.
answer_relevancy_metric = AnswerRelevancyMetric(model=judge_model)

# Build the dataset: one Golden containing the single question we want
# to test our app with. goldens=[...] is a list, so you could add more
# Golden(...) entries here to test multiple questions at once.
dataset = EvaluationDataset(
    goldens=[Golden(input="Who is the current president of the United States?")]
)

# For every Golden (test question) in the dataset:
for golden in dataset.goldens:
    # 1. Run it through our app: your_llm_app(golden.input) actually
    #    calls the function above and gets back the app's answer.
    # 2. Wrap the question + the app's answer in an LLMTestCase.
    # 3. Add that test case to the dataset so evaluate() can grade it.
    dataset.add_test_case(
        LLMTestCase(input=golden.input, actual_output=your_llm_app(golden.input))
    )

# Run the evaluation: for every test case in dataset.test_cases, deepeval
# asks the judge model to score it using every metric in the metrics
# list (here, just answer_relevancy_metric), then prints a report
# showing whether each test case passed or failed and why.
evaluate(test_cases=dataset.test_cases, metrics=[answer_relevancy_metric])
