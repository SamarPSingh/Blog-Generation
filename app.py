import uvicorn
from fastapi import FastAPI,Request
from fastapi.responses import JSONResponse
from llms import groqllm
from src.graphs.graph_builder import GraphBuilder
from src.llms.groqllm import GroqLLM

import os
from dotenv import load_dotenv
load_dotenv()

app = FastAPI()

os.environ["LANGSMITH_API_KEY"] = os.getenv("LANGCHAIN_API_KEY")

## API

@app.post("/blogs")
async def create_blogs(request:Request):
    data = await request.json()
    topic = data.get("topic","")
    language = data.get("language",'')

    if not topic:
        return JSONResponse(status_code=400, content={"error": "topic is required"})

    try:
        ## Get the llm object
        llm = GroqLLM().get_llm()

        ## Get the graph
        graph_builder = GraphBuilder(llm)
        if topic and language:
            graph = graph_builder.setup_graph(usecase="language")
            state = graph.invoke({"topic":topic,"current_language":language.lower()})
        else:
            graph = graph_builder.setup_graph(usecase="topic")
            state = graph.invoke({"topic":topic})
    except Exception as e:
        if "429" in str(e) or "rate_limit" in str(e).lower():
            return JSONResponse(status_code=429, content={"error": f"Groq rate limit reached: {e}"})
        return JSONResponse(status_code=500, content={"error": f"{type(e).__name__}: {e}"})

    return {"data":state}

if __name__ == "__main__":
    uvicorn.run("app:app",host="0.0.0.0",port=8000,reload=True)