"""
Repository Structure & Configuration Verification Tests.
"""
import os
import pytest
from pathlib import Path


def test_directory_structure_exists():
    """Verify that all core directories are present in the repository."""
    root_dir = Path(__file__).parent.parent
    expected_dirs = [
        root_dir / "docs",
        root_dir / "backend" / "app" / "api",
        root_dir / "backend" / "app" / "biomarkers",
        root_dir / "backend" / "app" / "core",
        root_dir / "backend" / "app" / "ml",
        root_dir / "backend" / "app" / "schemas",
        root_dir / "ml_pipeline" / "datasets",
        root_dir / "ml_pipeline" / "features",
        root_dir / "ml_pipeline" / "training",
        root_dir / "ml_pipeline" / "fusion",
        root_dir / "ml_pipeline" / "models",
        root_dir / "android" / "app" / "src" / "main",
        root_dir / "tests",
    ]
    for d in expected_dirs:
        assert d.exists(), f"Directory {d} does not exist"
        assert d.is_dir(), f"Path {d} is not a directory"


def test_documentation_files_exist():
    """Verify that all phase 1 architecture and specification files exist."""
    root_dir = Path(__file__).parent.parent
    expected_docs = [
        root_dir / "README.md",
        root_dir / "docs" / "architecture.md",
        root_dir / "docs" / "biomarkers_spec.md",
        root_dir / "docs" / "ml_pipeline_spec.md",
    ]
    for f in expected_docs:
        assert f.exists(), f"Documentation file {f} missing"
        assert f.stat().st_size > 100, f"Documentation file {f} is empty"


def test_configuration_loading():
    """Verify application configuration settings load cleanly."""
    from backend.app.core.config import settings
    assert settings.APP_NAME == "Smartphone Parkinson's Screening Backend"
    assert settings.PORT == 8000
    assert settings.MC_NUM_SAMPLES == 10000


def test_screening_schemas_serialization():
    """Verify Pydantic schemas serialize and validate as expected."""
    from backend.app.schemas.screening import (
        TouchPoint,
        TouchDrawingTask,
        VoiceAudioPayload,
        MultimodalScreeningRequest,
        ScreeningResponse,
        UncertaintyInterval
    )

    pt = TouchPoint(x=100.5, y=200.0, timestamp_ms=10.5)
    assert pt.x == 100.5

    task = TouchDrawingTask(task_type="archimedean_spiral", points=[pt] * 10)
    assert len(task.points) == 10

    resp = ScreeningResponse(
        screening_id="scr-1234",
        timestamp_utc="2026-08-28T10:00:00Z",
        fused_screening_risk_score=0.25,
        risk_category="Low Screening Risk",
        uncertainty_interval=UncertaintyInterval(
            confidence_level=0.95,
            lower_bound=0.15,
            upper_bound=0.35,
            epistemic_std=0.05
        )
    )
    assert "DOES NOT CONSTITUTE A MEDICAL DIAGNOSIS" in resp.medical_disclaimer
