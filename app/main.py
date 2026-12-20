
from dotenv import load_dotenv
from fastapi import FastAPI

load_dotenv()

from app.api.routes import router as clinic_router  # noqa: E402

app = FastAPI(
    title="Clinic Lead & Booking Intelligence API",
    version="1.0.0",
)

app.include_router(clinic_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}






