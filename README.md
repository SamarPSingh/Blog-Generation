# Blog Generation with Agentic AI

A REST API that writes blog posts from a topic and can translate them into Hindi or French. It is built with [FastAPI](https://fastapi.tiangolo.com/), [LangGraph](https://langchain-ai.github.io/langgraph/) and an LLM hosted on [Groq](https://groq.com/).

**Author:** Samar

## Features

- Generates a title and a detailed Markdown blog post from a topic
- Optionally translates the post into Hindi or French
- Returns clear error messages for invalid requests
- Can be opened in LangGraph Studio for visual debugging

## How it works

Each step is a node in a LangGraph graph. The API picks the graph based on whether the request includes a `language`.

**Topic only**

```mermaid
flowchart LR
    S([Start]) --> T[title_creation] --> C[content_generation] --> E([End])
```

**Topic and language**

```mermaid
flowchart LR
    S([Start]) --> T[title_creation] --> C[content_generation] --> R{route}
    R -->|hindi| H[hindi_translation] --> E([End])
    R -->|french| F[french_translation] --> E
```

## Project structure

```text
.
├── app.py                      # FastAPI app and the /blogs endpoint
├── langgraph.json              # LangGraph Studio configuration
├── request.json                # Example request body
├── pyproject.toml              # Project metadata and dependencies
├── requirements.txt            # Dependencies for pip
└── src/
    ├── graphs/graph_builder.py # Builds the topic and language graphs
    ├── llms/groqllm.py         # Configures the Groq model
    ├── nodes/blog_node.py      # Title, content, translation and routing
    └── states/blogstate.py     # Graph state and blog schema
```

## Getting started

### Prerequisites

- Python 3.12 or later
- A [Groq API key](https://console.groq.com/keys)
- [uv](https://docs.astral.sh/uv/) (recommended) or pip

### 1. Clone the repository

```bash
git clone https://github.com/SamarPSingh/Blog-Generation.git
cd Blog-Generation
```

### 2. Install the dependencies

With uv:

```bash
uv sync
```

Or with pip:

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
```

### 3. Set the environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

| Variable | Required | Description |
|---|---|---|
| `GROQ_API_KEY` | Yes | Groq API key |
| `GROQ_MODEL` | No | Groq model to use. Default: `openai/gpt-oss-20b`. It must support the `reasoning_effort` setting. |
| `LANGCHAIN_API_KEY` | No | LangSmith API key |
| `LANGCHAIN_PROJECT` | No | LangSmith project name |

Never commit `.env`. It is already listed in `.gitignore`.

### 4. Run the server

```bash
uv run app.py
```

If you installed with pip, run `python app.py` instead.

The API runs at `http://localhost:8000`.

## API reference

### `POST /blogs`

**Request body (JSON)**

| Field | Type | Required | Description |
|---|---|---|---|
| `topic` | string | Yes | What the blog is about |
| `language` | string | No | `hindi` or `french` (any letter case). Leave it out to skip translation. |

**Example request**

```bash
curl -X POST http://localhost:8000/blogs \
  -H "Content-Type: application/json" \
  -d '{"topic": "Agentic AI", "language": "french"}'
```

**Example response** (shortened)

```json
{
  "data": {
    "topic": "Agentic AI",
    "blog": {
      "title": "IA Agentique : La prochaine frontière de l'intelligence artificielle",
      "content": "# IA Agentique : ..."
    },
    "current_language": "french"
  }
}
```

`current_language` is only returned when the request includes a `language`.

**Status codes**

| Code | Meaning |
|---|---|
| `200` | The blog was generated |
| `400` | Invalid JSON, missing `topic`, wrong field type or unsupported language |
| `429` | Groq rate limit reached. Wait and try again. |
| `500` | Unexpected error. The `error` field has the details. |

### Using Postman

1. Create a `POST` request to `http://localhost:8000/blogs`.
2. Select **Body → raw → JSON**.
3. Paste the contents of `request.json` and click **Send**.

Translated posts can take around a minute, because the post is written first and then translated.

## LangGraph Studio

To view and debug the topic graph in LangGraph Studio:

```bash
uv run langgraph dev
```

## Adding a language

1. In `src/graphs/graph_builder.py`, add a translation node, its entry in the conditional edges and an edge to `END`.
2. In `app.py`, add the language to `SUPPORTED_LANGUAGES`.

`route_decision` already passes other language names through, so it needs no change.

## Author

**Samar**
