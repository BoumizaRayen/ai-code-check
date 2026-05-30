"""
AI-Code-Check (ACC) — Analysis API Routes
"""
import os
import json
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models import User, Analysis
from app.schemas import (
    AnalysisResponse, AnalysisListItem, FeatureDetail,
    StatsResponse, APIResponse,
)
from app.auth import get_current_user
from app.config import get_settings
from app.ai_engine.analyzer import ScoreAggregator

settings = get_settings()
router = APIRouter(prefix="/api/v1", tags=["Analysis"])

# Language detection by extension
EXTENSION_MAP = {
    ".py": "python",
    ".js": "javascript",
    ".ts": "typescript",
    ".dart": "dart",
    ".java": "java",
    ".cpp": "cpp",
    ".c": "c",
    ".cs": "csharp",
    ".go": "go",
    ".rb": "ruby",
    ".php": "php",
    ".swift": "swift",
    ".kt": "kotlin",
    ".rs": "rust",
}

# Reuse analyzer instance
analyzer = ScoreAggregator()


@router.post("/analyze/file", response_model=APIResponse)
async def analyze_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upload and analyze a source code file."""

    # Validate file extension
    filename = file.filename or "unknown"
    ext = Path(filename).suffix.lower()
    if ext not in EXTENSION_MAP:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Extension '{ext}' non supportée. Extensions acceptées: {', '.join(EXTENSION_MAP.keys())}",
        )

    # Read file content
    content = await file.read()

    # Validate file size
    if len(content) > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Fichier trop volumineux. Maximum: {settings.MAX_FILE_SIZE // (1024*1024)} MB",
        )

    # Decode content
    try:
        code = content.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Impossible de lire le fichier. Assurez-vous qu'il est encodé en UTF-8.",
        )

    if not code.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Le fichier est vide.",
        )

    # Detect language
    language = EXTENSION_MAP[ext]

    # Run analysis
    try:
        result = analyzer.analyze(code, language)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de l'analyse: {str(e)}",
        )

    # Count lines
    lines_of_code = len([l for l in code.split("\n") if l.strip()])

    # Save to database
    analysis = Analysis(
        user_id=current_user.id,
        filename=filename,
        language=language,
        lines_of_code=lines_of_code,
        file_size=len(content),
        score=result["score"],
        verdict=result["verdict"],
        confidence=result["confidence"],
        heuristic_score=result["heuristic_score"],
        ml_score=result["ml_score"],
        features_json=json.dumps(result["features"]),
        suspect_patterns_json=json.dumps(result["suspect_patterns"]),
        summary=result["summary"],
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    # Build response
    features = {
        k: FeatureDetail(**v) for k, v in result["features"].items()
    }

    response_data = AnalysisResponse(
        id=analysis.id,
        filename=analysis.filename,
        language=analysis.language,
        lines_of_code=analysis.lines_of_code,
        file_size=analysis.file_size,
        score=analysis.score,
        verdict=analysis.verdict,
        confidence=analysis.confidence,
        heuristic_score=analysis.heuristic_score,
        ml_score=analysis.ml_score,
        features=features,
        suspect_patterns=result["suspect_patterns"],
        summary=result["summary"],
        analyzed_at=analysis.analyzed_at,
    )

    return APIResponse(
        status="success",
        message="Analyse terminée",
        data=response_data.model_dump(),
    )


@router.get("/analyze/history", response_model=APIResponse)
def get_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 50,
    offset: int = 0,
):
    """Get analysis history for the current user."""
    analyses = (
        db.query(Analysis)
        .filter(Analysis.user_id == current_user.id)
        .order_by(Analysis.analyzed_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    items = [
        AnalysisListItem(
            id=a.id,
            filename=a.filename,
            language=a.language,
            lines_of_code=a.lines_of_code,
            score=a.score,
            verdict=a.verdict,
            confidence=a.confidence,
            analyzed_at=a.analyzed_at,
        ).model_dump()
        for a in analyses
    ]

    return APIResponse(status="success", data=items)


@router.get("/analyze/{analysis_id}", response_model=APIResponse)
def get_analysis(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get detailed analysis result by ID."""
    analysis = (
        db.query(Analysis)
        .filter(Analysis.id == analysis_id, Analysis.user_id == current_user.id)
        .first()
    )

    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analyse non trouvée",
        )

    features_raw = json.loads(analysis.features_json)
    features = {k: FeatureDetail(**v) for k, v in features_raw.items()}
    suspect_patterns = json.loads(analysis.suspect_patterns_json)

    response_data = AnalysisResponse(
        id=analysis.id,
        filename=analysis.filename,
        language=analysis.language,
        lines_of_code=analysis.lines_of_code,
        file_size=analysis.file_size,
        score=analysis.score,
        verdict=analysis.verdict,
        confidence=analysis.confidence,
        heuristic_score=analysis.heuristic_score,
        ml_score=analysis.ml_score,
        features=features,
        suspect_patterns=suspect_patterns,
        summary=analysis.summary,
        analyzed_at=analysis.analyzed_at,
    )

    return APIResponse(status="success", data=response_data.model_dump())


@router.delete("/analyze/{analysis_id}", response_model=APIResponse)
def delete_analysis(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete an analysis by ID."""
    analysis = (
        db.query(Analysis)
        .filter(Analysis.id == analysis_id, Analysis.user_id == current_user.id)
        .first()
    )

    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analyse non trouvée",
        )

    db.delete(analysis)
    db.commit()

    return APIResponse(status="success", message="Analyse supprimée")


@router.get("/stats/summary", response_model=APIResponse)
def get_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get user statistics summary."""
    analyses = (
        db.query(Analysis)
        .filter(Analysis.user_id == current_user.id)
        .all()
    )

    total = len(analyses)
    if total == 0:
        return APIResponse(
            status="success",
            data=StatsResponse(
                total_analyses=0,
                average_score=0.0,
                human_count=0,
                uncertain_count=0,
                ai_count=0,
                languages_analyzed={},
                recent_analyses=[],
            ).model_dump(),
        )

    avg_score = sum(a.score for a in analyses) / total
    human_count = sum(1 for a in analyses if a.verdict == "human")
    uncertain_count = sum(1 for a in analyses if a.verdict == "uncertain")
    ai_count = sum(1 for a in analyses if a.verdict == "ai_probable")

    # Languages breakdown
    lang_counter = {}
    for a in analyses:
        lang_counter[a.language] = lang_counter.get(a.language, 0) + 1

    # Recent
    recent = sorted(analyses, key=lambda a: a.analyzed_at, reverse=True)[:5]
    recent_items = [
        AnalysisListItem(
            id=a.id,
            filename=a.filename,
            language=a.language,
            lines_of_code=a.lines_of_code,
            score=a.score,
            verdict=a.verdict,
            confidence=a.confidence,
            analyzed_at=a.analyzed_at,
        ).model_dump()
        for a in recent
    ]

    return APIResponse(
        status="success",
        data=StatsResponse(
            total_analyses=total,
            average_score=round(avg_score, 1),
            human_count=human_count,
            uncertain_count=uncertain_count,
            ai_count=ai_count,
            languages_analyzed=lang_counter,
            recent_analyses=recent_items,
        ).model_dump(),
    )
