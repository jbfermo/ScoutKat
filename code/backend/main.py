#fastAPI entry point

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi.errors import RateLimitExceeded
from fastapi.responses import JSONResponse
from backend.rate_limiter import limiter
from backend.routes.predict import router as predict_router

app = FastAPI(
    title="Privacy Risk Detection API",
    version="1.0"
)

# Add rate limiter to app state
app.state.limiter = limiter

# custom rate limit exceeded handler
@app.exception_handler(RateLimitExceeded)
async def rate_limit_exceeded_handler(request, exc):
    return JSONResponse(
        status_code=429,
        content={"detail": "Too many requests. Limit: 50 requests per minute per IP"}
    )

# allow browser extension to connect (restricted to localhost only)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:8000",
        "http://localhost:8000",
    ],
    allow_credentials=True,
    allow_methods=["POST", "GET"],
    allow_headers=["Content-Type"],
)

app.include_router(predict_router)


@app.get("/")
def root():
    return {"message": "Privacy Risk Detection API is running."}
