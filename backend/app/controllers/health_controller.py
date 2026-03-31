import os
from app.models.health import HealthResponse

def get_health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        version=os.getenv("APP_VERSION", "0.1.0"),
        environment=os.getenv("APP_ENV", "development"),
    )