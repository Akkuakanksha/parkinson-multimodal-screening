"""
Core Application Configuration Module.
"""
from typing import List
import os

try:
    from pydantic_settings import BaseSettings
    class Settings(BaseSettings):
        APP_NAME: str = "Smartphone Parkinson's Screening Backend"
        APP_ENV: str = "development"
        DEBUG: bool = True
        HOST: str = "127.0.0.1"
        PORT: int = 8000
        LOG_LEVEL: str = "INFO"
        ALLOWED_ORIGINS: List[str] = ["*"]

        # ML Model Paths
        MODEL_DIR: str = "ml_pipeline/models"
        VOICE_MODEL_FILENAME: str = "voice_rf.joblib"
        VOICE_CALIBRATOR_FILENAME: str = "voice_calibrator.joblib"
        HANDWRITING_MODEL_FILENAME: str = "handwriting_rf.joblib"
        HANDWRITING_CALIBRATOR_FILENAME: str = "handwriting_calibrator.joblib"

        # Monte Carlo Configuration
        MC_NUM_SAMPLES: int = 10000
        MC_CONFIDENCE_LEVEL: float = 0.95

        class Config:
            env_file = ".env"
            env_file_encoding = "utf-8"
            extra = "ignore"

except ImportError:
    # Fallback in case pydantic_settings is not installed yet
    from pydantic import BaseModel
    class Settings(BaseModel):
        APP_NAME: str = os.getenv("APP_NAME", "Smartphone Parkinson's Screening Backend")
        APP_ENV: str = os.getenv("APP_ENV", "development")
        DEBUG: bool = os.getenv("DEBUG", "True").lower() in ("true", "1")
        HOST: str = os.getenv("HOST", "127.0.0.1")
        PORT: int = int(os.getenv("PORT", 8000))
        LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
        ALLOWED_ORIGINS: List[str] = ["*"]

        MODEL_DIR: str = os.getenv("MODEL_DIR", "ml_pipeline/models")
        VOICE_MODEL_FILENAME: str = os.getenv("VOICE_MODEL_FILENAME", "voice_rf.joblib")
        VOICE_CALIBRATOR_FILENAME: str = os.getenv("VOICE_CALIBRATOR_FILENAME", "voice_calibrator.joblib")
        HANDWRITING_MODEL_FILENAME: str = os.getenv("HANDWRITING_MODEL_FILENAME", "handwriting_rf.joblib")
        HANDWRITING_CALIBRATOR_FILENAME: str = os.getenv("HANDWRITING_CALIBRATOR_FILENAME", "handwriting_calibrator.joblib")

        MC_NUM_SAMPLES: int = int(os.getenv("MC_NUM_SAMPLES", 10000))
        MC_CONFIDENCE_LEVEL: float = float(os.getenv("MC_CONFIDENCE_LEVEL", 0.95))

settings = Settings()
