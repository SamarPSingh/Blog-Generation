import uvicorn
from fastapi import FastAPI,Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from src.graphs.graph_builder import GraphBuilder
from src.llms.groqllm import GroqLLM

import os
from dotenv import load_dotenv
load_dotenv()

app = FastAPI()

langsmith_api_key = os.getenv("LANGCHAIN_API_KEY")
if langsmith_api_key:
    os.environ["LANGSMITH_API_KEY"] = langsmith_api_key

SUPPORTED_LANGUAGES = ("hindi", "french")

## API

@app.post("/blogs")
async def create_blogs(request:Request):
    try:
        data = await request.json()
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "Request body must be a single valid JSON object"})

    if not isinstance(data, dict):
        return JSONResponse(status_code=400, content={"error": "Request body must be a JSON object"})

    topic = data.get("topic") or ""
    language = data.get("language") or ""

    if not isinstance(topic, str) or not isinstance(language, str):
        return JSONResponse(status_code=400, content={"error": "topic and language must be strings"})

    topic = topic.strip()
    language = language.strip().lower()

    if not topic:
        return JSONResponse(status_code=400, content={"error": "topic is required"})

    if language and language not in SUPPORTED_LANGUAGES:
        return JSONResponse(status_code=400, content={
            "error": f"Unsupported language '{language}'. Supported: {', '.join(SUPPORTED_LANGUAGES)}"
        })

    try:
        ## Get the llm object
        llm = GroqLLM().get_llm()

        ## Get the graph
        graph_builder = GraphBuilder(llm)
        if language:
            graph = graph_builder.setup_graph(usecase="language")
            state = await run_in_threadpool(graph.invoke, {"topic":topic,"current_language":language})
        else:
            graph = graph_builder.setup_graph(usecase="topic")
            state = await run_in_threadpool(graph.invoke, {"topic":topic})
    except Exception as e:
        if "429" in str(e) or "rate_limit" in str(e).lower():
            return JSONResponse(status_code=429, content={"error": f"Groq rate limit reached: {e}"})
        return JSONResponse(status_code=500, content={"error": f"{type(e).__name__}: {e}"})

    return {"data":state}

if __name__ == "__main__":
    uvicorn.run("app:app",host="0.0.0.0",port=8000,reload=True)