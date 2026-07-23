import os
from typing import Dict, Any, Optional

class ConfigurationManager:
    """
    Manages environment configurations, system parameter variations,
    and supports versioned configurations for deployments.
    """
    def __init__(self):
        self.configs_db: Dict[str, Dict[str, Any]] = {
            "v1": {
                "DATABASE_URL": "postgresql+asyncpg://postgres:postgres@localhost:5432/alphaforge",
                "REDIS_URL": "redis://localhost:6379/0",
                "PORT": 8000,
                "API_LOG_LEVEL": "INFO",
                "RATE_LIMIT_PER_MIN": 60,
                "SESSION_EXPIRY_HOURS": 24,
            },
            "v2": {
                "DATABASE_URL": "postgresql+asyncpg://postgres:postgres@localhost:5432/alphaforge",
                "REDIS_URL": "redis://localhost:6379/1", # shifted Redis database
                "PORT": 8000,
                "API_LOG_LEVEL": "DEBUG", # enabled trace logging
                "RATE_LIMIT_PER_MIN": 120, # higher limits
                "SESSION_EXPIRY_HOURS": 12,
            }
        }
        self.active_version = "v1"

    def get_config(self, version: Optional[str] = None) -> Dict[str, Any]:
        """Fetches settings corresponding to a specific version or fallback to active version."""
        ver = version or self.active_version
        return self.configs_db.get(ver, self.configs_db.get("v1", {}))

    def make_active(self, version: str) -> bool:
        """Promotes a configuration version to active/live."""
        if version in self.configs_db:
            self.active_version = version
            # Inject variables into os.environ for real-time compliance
            config = self.configs_db[version]
            for key, val in config.items():
                os.environ[key] = str(val)
            return True
        return False

    def update_config(self, version: str, key: str, value: Any) -> None:
        """Injects or updates a configuration parameter key-value pair under a version."""
        if version not in self.configs_db:
            self.configs_db[version] = {}
        self.configs_db[version][key] = value
        if version == self.active_version:
            os.environ[key] = str(value)
            
    def rollback_to(self, target_version: str) -> bool:
        """Triggers rollback to target configuration set."""
        return self.make_active(target_version)
