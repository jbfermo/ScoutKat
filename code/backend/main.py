#FastAPI entry point

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routes.predict import router as predict_router

app = FastAPI(
    title="Privacy Risk Detection API",
    version="1.0"
)

# Allow browser extension to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # You can restrict later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(predict_router)


@app.get("/")
def root():
    return {"message": "Privacy Risk Detection API is running."}
