
"""Grounded Assistant: local, document-grounded Q&A with guardrails and usage tracking."""
from pathlib import Path
import argparse
from assistant import GroundedAssistant
from usage_tracker import UsageTracker

ROOT = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser(description="Ask questions about the included company handbook.")
    parser.add_argument("--question", "-q", help="Ask one question and exit.")
    parser.add_argument("--docs", default=str(ROOT / "documents"), help="Folder containing .txt/.md documents.")
    args = parser.parse_args()

    assistant = GroundedAssistant.from_directory(args.docs)
    tracker = UsageTracker()
    print("\nGrounded Assistant | Ask questions about the supplied documents.")
    print("Type 'exit' to quit.\n")

    def ask(question):
        response = assistant.answer(question)
        usage = tracker.record(question, response["answer"])
        print(f"\nAssistant: {response['answer']}")
        if response["sources"]:
            print("Sources:")
            for source in response["sources"]:
                print(f"  - {source['file']} (chunk {source['chunk_id']}, score {source['score']:.3f})")
        print(f"Guardrail: {response['status']} | Estimated tokens: {usage['total_tokens']} | Estimated local cost: ${usage['estimated_cost_usd']:.6f}")
        print()

    if args.question:
        ask(args.question)
        return
    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break
        if question.lower() in {"exit", "quit"}:
            print("Goodbye.")
            break
        if question:
            ask(question)

if __name__ == "__main__":
    main()
