from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

import psutil
import platform
import logging
import os

from app.logging_config import setup_logging
from app.incident_detector import detect_incidents
from app.ai_analyzer import analyze_incident

logger = logging.getLogger(__name__)
class IncidentRequest(BaseModel):

    cpu_percent: float = Field(ge=0, le=100)
    memory_percent: float = Field(ge=0, le=100)
    disk_percent: float = Field(ge=0, le=100)


APP_NAME = os.getenv("APP_NAME", "AI DevOps Monitoring System")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")


# Configure logging
setup_logging()

logger = logging.getLogger(__name__)

app = FastAPI(
    title=APP_NAME,
    description="System Monitoring API",
    version=APP_VERSION
)


# Log every incoming API request
@app.middleware("http")
async def log_requests(request: Request, call_next):

    try:
        response = await call_next(request)

        logger.info(
            "API request completed",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code
            }
        )

        return response

    except Exception:
        logger.exception(
            "API request failed",
            extra={
                "method": request.method,
                "path": request.url.path
            }
        )
        raise


# Handle unexpected application errors
@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception
):

    logger.error(
        "Unexpected application error",
        exc_info=(type(exc), exc, exc.__traceback__)
    )

    return JSONResponse(
        status_code=500,
        content={
            "status": "Error",
            "message": "An internal server error occurred"
        }
    )


@app.get("/")
def home():

    logger.info("Homepage accessed")

    return {
        "message": "AI DevOps Monitoring System is running successfully with Docker and GitHub!"
    }


@app.get("/health")
def health_check():

    return {
        "status": "Healthy",
        "application": APP_NAME,
        "version": APP_VERSION,
        "success": True
    }

@app.get("/system")
def system_metrics():

    cpu_usage = psutil.cpu_percent(interval=1)

    memory = psutil.virtual_memory()

    disk = psutil.disk_usage("/")

    return {
        "hostname": platform.node(),
        "operating_system": platform.system(),
        "cpu_usage_percent": cpu_usage,
        "memory_usage_percent": memory.percent,
        "memory_total_gb": round(
            memory.total / (1024 ** 3), 2
        ),
        "disk_usage_percent": disk.percent
    }

@app.post("/incidents/analyze")
def analyze_incidents(request: IncidentRequest):

    incidents = detect_incidents(
        request.cpu_percent,
        request.memory_percent,
        request.disk_percent
    )

    logger.info(
        "Incident analysis completed",
        extra={
            "incident_count": len(incidents)
        }
    )

    return {
        "status": "Success",
        "incident_count": len(incidents),
        "incidents": incidents
    }


@app.get("/incidents/current")
def current_incidents():

    # Collect current CPU usage
    cpu_usage = psutil.cpu_percent(interval=1)

    # Collect current memory usage
    memory = psutil.virtual_memory()

    # Collect current disk usage
    disk = psutil.disk_usage("/")

    # Detect incidents using collected metrics
    incidents = detect_incidents(
        cpu_usage,
        memory.percent,
        disk.percent
    )

    logger.info(
        "Current incident detection completed",
        extra={
            "incident_count": len(incidents)
        }
    )

    return {
        "status": "Success",
        "metrics": {
            "cpu_percent": cpu_usage,
            "memory_percent": memory.percent,
            "disk_percent": disk.percent
        },
        "incident_count": len(incidents),
        "incidents": incidents
    }

@app.post("/incidents/ai-analyze")
def ai_analyze_incidents(request: IncidentRequest):

    # Detect incidents using existing rules
    incidents = detect_incidents(
        request.cpu_percent,
        request.memory_percent,
        request.disk_percent
    )

    # If no incidents are detected, AI analysis is unnecessary
    if not incidents:
        return {
            "status": "Success",
            "message": "No incidents detected. AI analysis not required.",
            "incident_count": 0,
            "incidents": []
        }

    analyzed_incidents = []

    # Analyze each detected incident using Gemini
    for incident in incidents:

        try:
            ai_analysis = analyze_incident(incident)

            analyzed_incidents.append({
                **incident,
                "ai_analysis": ai_analysis
            })

        except Exception:
            logger.exception(
                "AI incident analysis failed",
                extra={
                    "metric": incident["metric"]
                }
            )

            analyzed_incidents.append({
                **incident,
                "ai_analysis": None,
                "ai_status": "Unavailable"
            })

    return {
        "status": "Success",
        "incident_count": len(incidents),
        "incidents": analyzed_incidents
    }