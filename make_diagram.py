"""Render the LangGraph state machine to graph.png."""

import sys
from pathlib import Path

# Allow running as plain `python make_diagram.py` from inside the project folder
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv(Path(__file__).with_name(".env"))

from youtube_thumbnail_designer.graph import build_graph  # noqa: E402

graph = build_graph()
png_bytes = graph.get_graph().draw_mermaid_png()
out = Path(__file__).parent / "graph.png"
out.write_bytes(png_bytes)
print(f"Saved {out}")
