from fastapi import APIRouter
from .routes import upload, train, predict, segments, metrics, insights, analytics

api_router = APIRouter()
api_router.include_router(upload.router, prefix="/upload", tags=["upload"])
api_router.include_router(train.router, prefix="/train", tags=["train"])
api_router.include_router(predict.router, prefix="/predict", tags=["predict"])
api_router.include_router(segments.router, prefix="/segments", tags=["segments"])
api_router.include_router(metrics.router, prefix="/metrics", tags=["metrics"])
api_router.include_router(insights.router, prefix="/insights", tags=["insights"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
