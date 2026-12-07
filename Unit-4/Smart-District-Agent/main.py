"""Entry point: python main.py  (interactive)  |  python main.py --demo  (5 scenarios)"""
import argparse
import logging
import sys

from graph import build_graph

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)

SCENARIOS = [
    "Find hospitals in Kovai.",
    "Find food places in Chennai.",
    "Find hospitals and shopping places in Erode.",
    "Find all available places in Salem.",
    "Find hospitals in Madurai.",
]


def ask(app, query: str) -> str:
    state = app.invoke({"query": query, "specialist_results": [], "categories": []})
    return state["final_answer"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true", help="run the five test scenarios")
    args = parser.parse_args()

    try:
        app = build_graph()
    except Exception as exc:
        print(f"Startup error: {exc}")
        sys.exit(1)

    if args.demo:
        for q in SCENARIOS:
            print(f"\n{'=' * 70}\nUSER: {q}\n{'=' * 70}")
            try:
                print(ask(app, q))
            except Exception as exc:
                print(f"Error: {exc}")
        return

    print("Smart District Assistant (type 'exit' to quit)")
    while True:
        q = input("\nYou: ").strip()
        if q.lower() in {"exit", "quit"}:
            break
        if q:
            try:
                print("\n" + ask(app, q))
            except Exception as exc:
                print(f"Error: {exc}")


if __name__ == "__main__":
    main()
