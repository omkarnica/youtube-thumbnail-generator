# YouTube Thumbnail Designer — Reflexion Agent

A LangGraph reflexion agent that designs YouTube thumbnails by iteratively generating, criticising, and refining images until the result is click-worthy.

## What it does

Given a video topic the agent:

1. **Searches the web** (Tavily) for visual hooks and thumbnail references
2. **Writes an image prompt** tailored to the topic and research
3. **Generates a thumbnail** (1536×1024 PNG) via OpenAI image generation
4. **Critiques the thumbnail** using a GPT-4o vision LLM that returns a structured rating (1–10) and actionable feedback
5. **Loops** — if the rating is below the target, the critique is fed back to the prompt writer and a new image is generated
6. **Saves** the best thumbnail (`final.png`) and a full iteration report (`report.md`)

## Architecture

![Graph](graph.png)

Five nodes connected by one conditional edge that drives the refinement loop:

```
START → web_search → prompt_writer → generator → critic
                         ↑                           |
                         └─── (rating < target) ─────┤
                                                      |
                                              (rating ≥ target
                                               OR max iterations)
                                                      ↓
                                                    saver → END
```

## Setup

**Requirements:** Python 3.13+, `uv`

```bash
git clone <your-fork-url>
cd youtube_thumbnail_designer
uv sync
```

Create a `.env` file in the project root:

```
OPENAI_API_KEY=sk-...
TAVILY_API_KEY=tvly-...
```

## Usage

```bash
# Basic run
python -m youtube_thumbnail_designer.main "Why Python is the best language"

# Stream node updates live
python -m youtube_thumbnail_designer.main "Why Python is the best language" --stream

# Custom target rating and iteration cap
python -m youtube_thumbnail_designer.main "Why Python is the best language" \
    --stream --target-rating 9 --max-iterations 5
```

**Options:**

| Flag | Default | Description |
|------|---------|-------------|
| `--stream` | off | Print each node update as it runs |
| `--target-rating` | 8 | Stop when critic score reaches this (1–10) |
| `--max-iterations` | 3 | Hard cap on generation attempts |

## Outputs

Each run creates a timestamped folder under `outputs/`:

```
outputs/20260524_214932_Why_Python_is_the_best_language/
    iter_1.png      # first generated thumbnail
    iter_2.png      # second attempt (if loop fired)
    final.png       # best-rated thumbnail
    report.md       # full history: prompts, scores, critiques
```

## Graph diagram

```bash
python make_diagram.py    # writes graph.png
```

## Project structure

```
youtube_thumbnail_designer/
    __init__.py         load_dotenv so submodules pick up API keys
    state.py            ThumbnailState TypedDict with append reducer on history
    prompts.py          system prompts for prompt_writer and critic nodes
    tools.py            Tavily web search wrapper
    nodes.py            5 node functions + should_continue routing function
    graph.py            build_graph() — wires nodes and edges, returns compiled graph
    main.py             CLI entry point (invoke or stream)
make_diagram.py         renders graph.png via draw_mermaid_png()
graph.png               committed graph visualisation
outputs/                gitignored — run reports and PNGs
```

## Notes on changes from the architecture

- **Image model:** Used `gpt-image-1` instead of `dall-e-3`. The `dall-e-3` model was unavailable on the project API key. `gpt-image-1` is OpenAI's current image generation model and uses the same `images.generate()` API call.
- **Image size:** Changed from `1792x1024` to `1536x1024`. The `1792x1024` size is specific to DALL-E 3 and not supported by `gpt-image-1`. `1536x1024` is the closest 3:2 landscape size supported by `gpt-image-1` and maintains the wide 16:9-ish aspect ratio suitable for YouTube thumbnails.
