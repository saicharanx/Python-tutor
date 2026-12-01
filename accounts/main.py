
from fastapi import FastAPI

# Create the FastAPI application
app = FastAPI(
    title="Python Tutor - Accounts Service",
    description="Authentication, student accounts, notes and progress APIs",
    version="1.0.0"
)


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "accounts"
    }
