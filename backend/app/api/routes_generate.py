"""Generation and editing endpoints."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.core.config import Settings, get_settings
from app.core.rate_limit import rate_limit
from app.pipeline import DesignPipeline, get_pipeline
from app.schemas.design import EditRequest, GenerateRequest, GenerateResponse

router = APIRouter()


@router.post("/generate", response_model=GenerateResponse, dependencies=[Depends(rate_limit)])
def generate(
    request: GenerateRequest,
    pipeline: Annotated[DesignPipeline, Depends(get_pipeline)],
) -> GenerateResponse:
    return pipeline.run_generate(request)


@router.post("/edit", response_model=GenerateResponse, dependencies=[Depends(rate_limit)])
def edit(
    request: EditRequest,
    pipeline: Annotated[DesignPipeline, Depends(get_pipeline)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> GenerateResponse:
    code_kb = len((request.html + request.css).encode("utf-8")) / 1024
    if code_kb > settings.max_input_code_kb:
        raise HTTPException(status_code=413, detail="Input code exceeds size limit.")
    return pipeline.run_edit(request)
