from fastapi import FastAPI

app = FastAPI(
    title="CareerAI Copilot",
    description="AI-powered job application assistant",
    version="0.1.0",
)


@app.get("/")
def home():
    return {
        "message": "CareerAI Copilot API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }