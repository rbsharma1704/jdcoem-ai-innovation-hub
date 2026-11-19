"""
Configuration module for the AI Innovation Hub.
Reads from environment variables with safe development defaults.
"""
import os

class Settings:
    APP_NAME: str = os.getenv("APP_NAME", "JD College of Engineering and Management — AI Innovation Hub")
    APP_ENV: str = os.getenv("APP_ENV", "development")
    APP_PORT: int = int(os.getenv("APP_PORT", "8000"))
    APP_HOST: str = os.getenv("APP_HOST", "0.0.0.0")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-institutional-sandbox")
    
    # SQLite default for zero-friction local run; seamless switch to postgresql://
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./ai_hub.db")
    
    # Upload limits
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./uploads")
    MAX_UPLOAD_BYTES: int = int(os.getenv("MAX_UPLOAD_BYTES", str(25 * 1024 * 1024))) # 25 MB
    
    # Pilot parameters
    PILOT_STUDENT_TARGET: int = int(os.getenv("PILOT_STUDENT_TARGET", "50"))
    PILOT_ALLOWANCE_INR: int = int(os.getenv("PILOT_ALLOWANCE_INR", "20000"))
    MAX_MISSED_MILESTONES_BEFORE_RISK: int = int(os.getenv("MAX_MISSED_MILESTONES_BEFORE_RISK", "2"))
    RESUBMISSION_WINDOW_DAYS: int = int(os.getenv("RESUBMISSION_WINDOW_DAYS", "14"))
    AUDIT_SAMPLING_PERCENT: int = int(os.getenv("AUDIT_SAMPLING_PERCENT", "10"))
    
    # Mocks
    MOODLE_MOCK_ENABLED: bool = os.getenv("MOODLE_MOCK_ENABLED", "true").lower() == "true"
    AI_PROVIDER_MOCK_ENABLED: bool = os.getenv("AI_PROVIDER_MOCK_ENABLED", "true").lower() == "true"

settings = Settings()
