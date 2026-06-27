from fastapi import FastAPI
from src.api.routes import agent, audio, memory
from src.api.middleware import RequestTimeMiddleware

app = FastAPI(title="Jarvis API", version="1.0.0")

app.add_middleware(RequestTimeMiddleware)

app.include_router(agent.router)
app.include_router(audio.router)
app.include_router(memory.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.api.server:app", host="0.0.0.0", port=8000, reload=True)
