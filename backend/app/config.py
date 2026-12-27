"""Application settings and the single source of truth for NimbusLab limits."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Values supplied by the environment; secrets never live in source code."""

    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_database: str = "nimbuslab"
    jwt_secret: str = "development-only-change-me"
    jwt_algorithm: str = "HS256"
    jwt_expiration_minutes: int = 60
    frontend_origin: str = "http://localhost:5173"
    roll_number: str = "25003201309"
    commit_hash: str = "YOUR_COMMIT_HASH"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()

# System parameters are kept here so services and algorithms share one source.
SYSTEM_CONFIG = {
    "host_count": 4,
    "physical_cpu_cores_per_host": 16,
    "ram_gb_per_host": 32,
    "cpu_overcommit_ratio": 1.5,
    "vcpu_capacity_per_host": 24,
    "ram_overcommit_allowed": False,
    "default_placement_algorithm": "best_fit",
    "placement_algorithms": ["best_fit", "first_fit"],
    "cpu_rate_per_vcpu_hour": 3.0,
    "ram_rate_per_gb_hour": 0.50,
    "problem_number": 1,
}

OS_IMAGES = (
    "Ubuntu 24.04",
    "Ubuntu 22.04",
    "Debian 12",
    "Windows Server 2022",
)
