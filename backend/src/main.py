from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="CaféVisão API",
    description="API para diagnóstico de folhas de café via visão computacional",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "cafevisao-backend"}

@app.get("/")
async def root():
    return {
        "message": "CaféVisão API",
        "version": "0.1.0",
        "docs": "/docs"
    }

from .analyses import router
app.include_router(router)
