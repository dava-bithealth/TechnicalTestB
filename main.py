import uvicorn
from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(title="Refactored RAG Architecture")

# Register the routes
app.include_router(router)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)