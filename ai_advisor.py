
import pandas as pd
import json
import urllib.request
import urllib.error
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"

MODEL = "qwen2.5:3b"

OLLAMA_URL = "http://localhost:11434/api/chat"


def build_context(retailer):

    segments = pd.read_csv(
        DATA_DIR / "segment_summary.csv"
    )

    experiments = pd.read_csv(
        DATA_DIR / "experiment_results.csv"
    )

    optimization = pd.read_csv(
        DATA_DIR / "optimization_results.csv"
    )

    context = {
        "retailer": retailer,

        "customer_segments": segments[
            segments["retailer"] == retailer
        ].to_dict(orient="records"),

        "experiment_results": experiments[
            experiments["Retailer"] == retailer
        ].to_dict(orient="records"),

        "optimization_results": optimization[
            optimization["Retailer"] == retailer
        ].to_dict(orient="records")
    }

    if not context["customer_segments"]:
        raise ValueError("Unknown retailer")

    return context


def generate_advice(retailer, question):

    context = build_context(retailer)

    instructions = """
You are CarrotIQ, a grocery retailer growth advisor.

Your goal is to increase incremental GTV
while protecting retailer contribution.

Follow these rules:

1. Use only the supplied analytical evidence.
2. Never invent numerical results.
3. All data is synthetic.
4. Optimization results are projections.
5. Statistical significance applies to GTV,
   not contribution.
6. P-values are exploratory and unadjusted.
7. Do not claim real-world financial improvements.
8. Recommend a controlled pilot before rollout.
9. The optimizer is not budget-constrained.
10. Explain growth and profitability tradeoffs.

Structure your response:

- Executive recommendation
- Supporting evidence
- Customer targeting strategy
- Financial tradeoffs
- Risks and limitations
- Proposed validation experiment
- Success metrics

Be concise and specific to the retailer.
"""

    payload = {
        "model": MODEL,

        "messages": [
            {
                "role": "system",
                "content": instructions
            },
            {
                "role": "user",
                "content": (
                    f"Retailer data: {context}\n\n"
                    f"Question: {question}"
                )
            }
        ],

        "stream": False,

        "options": {
            "temperature": 0.1,
            "num_ctx": 8192,
            "num_predict": 1000
        }
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json"
        }
    )

    try:

        with urllib.request.urlopen(
            request, timeout=300
        ) as response:

            result = json.loads(response.read())

        return result["message"]["content"]

    except urllib.error.URLError as error:

        raise RuntimeError(
            f"Ollama connection failed: {error}. "
            "Check that Ollama is running "
            "and the model is downloaded."
        ) from error


if __name__ == "__main__":

    retailer = "Market Central"

    question = (
        "Which retention strategy should we "
        "prioritize to increase incremental GTV "
        "while protecting profitability?"
    )

    print("\nCARROTIQ AI GROWTH ADVISOR\n")

    print("Retailer:", retailer)

    print("Question:", question)

    print("\nGenerating recommendation...\n")

    advice = generate_advice(
        retailer,
        question
    )

    print(advice)
