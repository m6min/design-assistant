"""Generation and editing endpoints. Keep routes thin; delegate to the pipeline."""
from fastapi import APIRouter, Depends, HTTPException

from app.core.config import Settings, get_settings
from app.pipeline import DesignPipeline, get_pipeline
from app.schemas.design import EditRequest, GenerateRequest, GenerateResponse

router = APIRouter()


@router.post("/generate", response_model=GenerateResponse)
def generate(
    request: GenerateRequest,
    pipeline: DesignPipeline = Depends(get_pipeline),
) -> GenerateResponse:
    return pipeline.run_generate(request)


@router.post("/edit", response_model=GenerateResponse)
def edit(
    request: EditRequest,
    pipeline: DesignPipeline = Depends(get_pipeline),
    settings: Settings = Depends(get_settings),
) -> GenerateResponse:
    code_kb = len((request.html + request.css).encode("utf-8")) / 1024
    if code_kb > settings.max_input_code_kb:
        raise HTTPException(status_code=413, detail="Input code exceeds size limit.")
    return pipeline.run_edit(request)
