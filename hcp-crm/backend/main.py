from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import chat, interactions, hcp, hcp_history
from database import engine, Base

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="HCP-CRM API",
    description="Healthcare Professional CRM with AI Agent",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router, prefix="/api", tags=["Chat"])
app.include_router(interactions.router, prefix="/api/interactions", tags=["Interactions"])
app.include_router(hcp.router, prefix="/api/hcp", tags=["HCP"])
app.include_router(hcp_history.router, prefix="/api/hcp", tags=["HCP History"])


@app.get("/")
async def root():
    return {
        "message": "HCP-CRM API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.on_event("startup")
async def startup_event():
    print("🚀 HCP-CRM API started successfully!")
    print("📚 API Docs: http://localhost:8000/docs")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
