# src.moon.yantra_config.py
"""
Configuration for Yantra components.
Defines paths and settings for data versioning, observability, and monitoring.
"""
from pathlib import Path


class YantraConfig:
    """
    Central configuration for all Yantra components.
    """
    
    # Data Versioning (DVC)
    DVC_CONFIG = {
        "domain_root_path": "data/raw",
        "output_dir_path": "data/processed",
        "commit_message": "Data sync",
        "remote_name": "minio",
        "remote_url": "s3://mlops-data"
    }
    
    # Experiment Tracking (MLflow)
    MLFLOW_CONFIG = {
        "tracking_uri": "http://localhost:5000",
        "experiment_name": "moon-experiments"
    }
    
    # Orchestration (Prefect)
    PREFECT_CONFIG = {
        "default_retries": 3,
        "log_prints": True
    }
    
    # Monitoring (Evidently)
    MONITORING_CONFIG = {
        "reports_dir": "reports",
        "default_output": "quality_report.html"
    }
    
    @classmethod
    def get_data_paths(cls):
        """Get data versioning paths"""
        return {
            "input": Path(cls.DVC_CONFIG["domain_root_path"]),
            "output": Path(cls.DVC_CONFIG["output_dir_path"])
        }
    
    @classmethod
    def ensure_directories(cls):
        """Create necessary directories if they don't exist"""
        paths = cls.get_data_paths()
        for path in paths.values():
            path.mkdir(parents=True, exist_ok=True)
        
        # Create reports directory
        Path(cls.MONITORING_CONFIG["reports_dir"]).mkdir(parents=True, exist_ok=True)
