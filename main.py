"""
Step 6 — Run the graph.

    python -m youtube_thumbnail_designer.main "Why Python is the best language"
    python -m youtube_thumbnail_designer.main "Why Python is the best language" --stream
"""

import argparse
import sys
from pathlib import Path

from dotenv import load_dotenv


def positive_int(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def rating_value(value: str) -> int:
    number = positive_int(value)
    if number > 10:
        raise argparse.ArgumentTypeError("must be between 1 and 10")
    return number


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the YouTube thumbnail designer graph.")
    parser.add_argument(
        "topic",
        nargs="?",
        default="Why Python is the best language",
        help="Video topic or title to design a thumbnail for.",
    )
    parser.add_argument(
        "--stream",
        action="store_true",
        help="Print each LangGraph node update as it runs.",
    )
    parser.add_argument(
        "--target-rating",
        type=rating_value,
        default=8,
        help="Stop once the critic rating reaches this score.",
    )
    parser.add_argument(
        "--max-iterations",
        type=positive_int,
        default=3,
        help="Maximum number of thumbnail generation attempts.",
    )
    return parser.parse_args()


def main():
    if __package__ in {None, ""}:
        print(
            "Run this as a package from the parent directory:\n"
            "  python -m youtube_thumbnail_designer.main \"Your topic\"",
            file=sys.stderr,
        )
        raise SystemExit(2)

    load_dotenv(Path(__file__).with_name(".env"))
    args = parse_args()

    from .graph import build_graph

    graph = build_graph()

    initial = {
        "topic":          args.topic,
        "target_rating":  args.target_rating,
        "max_iterations": args.max_iterations,
        "iteration":      0,
        "rating":         0,
        "critique":       "",
        "history":        [],
    }

    if args.stream:
        for chunk in graph.stream(initial, stream_mode="updates"):
            for node, update in chunk.items():
                print(f"\n[{node}]  ->  keys: {list(update.keys())}")
                if "rating" in update:
                    print(f"  rating: {update['rating']}/10")
                if "critique" in update:
                    print(f"  critique: {update['critique']}")
                if "image_path" in update:
                    print(f"  image:  {update['image_path']}")
    else:
        final = graph.invoke(initial)
        print(f"\nDone. {final['rating']}/10 after {final['iteration']} iteration(s)")
        print(f"Report: {final['final_report']}")


if __name__ == "__main__":
    main()
