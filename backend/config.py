import os
from pathlib import Path
from datetime import timedelta

BASE_DIR = Path(__file__).resolve().parent.parent

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-before-production")

    DATABASE_PATH = os.getenv(
        "DATABASE_PATH",
        str(BASE_DIR / "academic_workload.db")
    )

    JWT_SECRET_KEY = os.getenv(
        "JWT_SECRET_KEY",
        SECRET_KEY
    )

    JWT_ALGORITHM = "HS256"

    JWT_ACCESS_TOKEN_EXPIRES = timedelta(seconds=60)

    TESTING = False


class TestingConfig(Config):
    TESTING = True
    DATABASE_PATH = ":memory:"
    SECRET_KEY = "test-secret-only"
    JWT_SECRET_KEY = "test-jwt-secret-only-32-bytes-min"
