"""
POST /upload: accept CSV file, save under data_dir, return summary.
"""
import shutil
from pathlib import Path

from fastapi import APIRouter, File, UploadFile, HTTPException

from app.config import get_settings
from app.models.schemas import UploadResponse

router = APIRouter()


@router.post("", response_model=UploadResponse)
async def upload_csv(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed.")
    settings = get_settings()
    data_dir = Path(settings.data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    dest = data_dir / file.filename
    try:
        with dest.open("wb") as f:
            shutil.copyfileobj(file.file, f)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {e}")

    import pandas as pd
    df = pd.read_csv(dest)
    return UploadResponse(
        filename=file.filename,
        path=str(dest.relative_to(data_dir)),
        rows=len(df),
        columns=list(df.columns),
    )
