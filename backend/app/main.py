from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Health router import karein
from app.api.v1.endpoints import health
from app.api.v1.endpoints import auth
from app.api.v1.endpoints import protected_demo
from app.api.v1.endpoints import routes
from app.api.v1.endpoints import hierarchy



app = FastAPI(
    title="ChaloBus API",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Enable CORS for frontend web apps
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],  # Aapke React app ka origin
    allow_credentials=True,
    allow_methods=["*"],  # Sabhi HTTP methods allow karein (GET, POST, etc.)
    allow_headers=["*"],  # Sabhi headers allow karein (Authorization wagaira)
)

@app.get("/")
def root():
    return {"message": "Welcome to ChaloBus API v1"}

# Health router register karna (prefix /api/v1 lagane se URL /api/v1/health ban jayega)
app.include_router(health.router, prefix="/api/v1")

app.include_router(auth.router, prefix="/api/v1")

app.include_router(protected_demo.router)

app.include_router(routes.router, prefix="/api/v1")





app.include_router(hierarchy.router, prefix="/api/v1")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)