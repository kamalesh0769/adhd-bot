"""
ADHD Awareness Chatbot - FastAPI Application
=============================================

This is the main entry point for the ADHD Awareness Chatbot API.
It sets up the FastAPI application with all routes and middleware.

Usage:
    Development: uvicorn main:app --reload
    Production: gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
"""

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
import time
import logging

from app.core.config import settings
from app.models.schemas import AskRequest, AskResponse, ErrorResponse, HealthResponse
from app.services.ai_service import get_ai_service
from app.utils.behavior_detector import analyze_behavior, BehaviorType


# Configure logging
logging.basicConfig(
    level=logging.INFO if not settings.debug else logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler.
    
    This handles startup and shutdown events for the application.
    Use this for initializing connections, loading models, etc.
    """
    # Startup
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info(f"Using Groq model: {settings.groq_model}")
    
    # Initialize AI service (validates API key)
    try:
        get_ai_service()
        logger.info("AI service initialized successfully")
    except ValueError as e:
        logger.warning(f"AI service not initialized: {e}")
        logger.warning("API will return errors for /ask requests until API key is configured.")
    except Exception as e:
        logger.error(f"Unexpected error initializing AI service: {e}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application")


# Create the FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
## ADHD Awareness Chatbot API

An AI-powered assistant designed to help college professors understand and support 
students who may have ADHD or ADHD-like behaviors.

### Features
- **Behavior Detection**: Automatically identifies behavior types (hyperactivity, inattention, impulsivity)
- **Practical Strategies**: Provides actionable classroom strategies
- **Safe Guidance**: Never diagnoses or gives medical advice

### Usage
Send a POST request to `/api/v1/ask` with your question about student behavior.
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)


# Configure CORS (Cross-Origin Resource Sharing)
# This allows the API to be called from web applications
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Custom exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
) -> JSONResponse:
    """
    Handle validation errors with user-friendly messages.
    
    This converts Pydantic validation errors into a clear format
    that clients can understand and display to users.
    """
    errors = []
    for error in exc.errors():
        field = ".".join(str(loc) for loc in error["loc"])
        message = error["msg"]
        errors.append(f"{field}: {message}")
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Validation failed",
            "detail": "; ".join(errors),
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(
    request: Request,
    exc: Exception
) -> JSONResponse:
    """
    Handle unexpected errors gracefully.
    
    This ensures that internal errors don't expose sensitive
    information while still providing useful feedback.
    """
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "An unexpected error occurred",
            "detail": "Please try again later or contact support if the problem persists.",
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        },
    )


# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """
    Add response time header to all responses.
    
    This is useful for monitoring and debugging performance.
    """
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = f"{process_time:.3f}s"
    return response


# =============================================================================
# API Routes
# =============================================================================

@app.get(
    "/",
    summary="Root endpoint",
    description="Returns basic API information",
    tags=["General"],
)
async def root():
    """Root endpoint providing basic API information."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
        "health": f"{settings.api_prefix}/health",
    }


@app.get(
    f"{settings.api_prefix}/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Check if the API is running and healthy",
    tags=["General"],
)
async def health_check():
    """
    Health check endpoint.
    
    This can be used by monitoring systems to verify the API is operational.
    """
    return HealthResponse(
        status="healthy",
        version=settings.app_version,
    )


@app.post(
    f"{settings.api_prefix}/ask",
    response_model=AskResponse,
    summary="Ask a question",
    description="Submit a question about student behavior and receive guidance",
    responses={
        200: {
            "description": "Successful response with guidance",
            "model": AskResponse,
        },
        422: {
            "description": "Validation error",
            "model": ErrorResponse,
        },
        500: {
            "description": "Server error",
            "model": ErrorResponse,
        },
    },
    tags=["Chatbot"],
)
async def ask_question(request: AskRequest):
    """
    Process a professor's question and return AI-generated guidance.
    
    This endpoint:
    1. Validates the incoming question
    2. Detects behavior type in the question
    3. Generates an AI response with practical strategies
    4. Returns the response with behavior classification
    
    The response includes:
    - Explanation of what might be happening
    - Actionable strategies for the professor
    - Extra tips when relevant
    - A reminder that this is not medical advice
    
    Args:
        request: The ask request containing the question
        
    Returns:
        AskResponse: The AI-generated response with guidance
        
    Raises:
        HTTPException: If there's an error processing the request
    """
    logger.info(f"Processing question: {request.question[:100]}...")
    
    try:
        # Detect behavior type for context
        analysis = analyze_behavior(request.question)
        behavior_type = analysis.behavior_type
        behavior_name = (
            behavior_type.value 
            if behavior_type != BehaviorType.UNKNOWN 
            else None
        )
        
        # Get AI service and generate response
        ai_service = get_ai_service()
        answer = await ai_service.generate_response(request.question)
        
        logger.info(f"Response generated successfully for behavior type: {behavior_name}")
        
        return AskResponse(
            answer=answer,
            behavior_detected=behavior_name,
        )
        
    except ValueError as e:
        logger.error(f"Configuration error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Service configuration error. Please check API settings.",
        )
        
    except Exception as e:
        logger.error(f"Error generating response: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate response. Please try again.",
        )


# =============================================================================
# Development server
# =============================================================================

if __name__ == "__main__":
    import uvicorn
    
    # Run the development server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level="info",
    )
