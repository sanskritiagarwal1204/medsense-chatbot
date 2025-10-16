from medsense import Chatbot
def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--severity", type=int, default=None)
    p.add_argument("--duration_days", type=int, default=None)
    p.add_argument("--age_group", type=str, default=None)
    p.add_argument("question", nargs="*", help="Your question")
    args = p.parse_args()
    q = " ".join(args.question) if args.question else input("Your question: ")
    bot = Chatbot()
    out = bot.answer(q, severity=args.severity, duration_days=args.duration_days, age_group=args.age_group)
    print("\n" + out["text"])
    if out.get("citations"):
        print("\nCitations:", "; ".join(out["citations"]))
if __name__ == "__main__":
    main()
