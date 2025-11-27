# src.moon.yantra_implementation.py
"""
Implementation of Yantra components for The Upper Moon project.
Integrates data versioning, experiment tracking, quality monitoring, and orchestration.
"""
import pandas as pd
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime

# Yantra imports
from nikhil.yantra.domain.data_versioning.dvc_tracker import DVCDataTracker
from nikhil.yantra.domain.observability.mlflow_tracker import MLflowTracker
from nikhil.yantra.domain.monitoring.quality import QualityMonitor
from nikhil.yantra.domain.orchestration.prefect_utils import yantra_task

from .yantra_config import YantraConfig


class MoonDataVersioning:
    """
    Data versioning wrapper using DVC.
    Simplifies data tracking and synchronization.
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize data versioning.
        
        Args:
            config_path: Path to DVC config YAML. If None, generates from YantraConfig.
        """
        if config_path:
            self.tracker = DVCDataTracker(config_path)
        else:
            # Generate config file from YantraConfig
            import yaml
            config_file = Path("dvc_config.yaml")
            
            # Ensure paths are strings for YAML
            dvc_config = YantraConfig.DVC_CONFIG.copy()
            
            with open(config_file, "w") as f:
                yaml.dump(dvc_config, f)
            
            print(f"⚙️ Generated DVC config at {config_file}")
            self.tracker = DVCDataTracker(str(config_file))
    
    def track_data(self, path: Optional[Path] = None):
        """Track data with DVC"""
        if self.tracker:
            self.tracker.track(path)
        else:
            print("❌ DVC tracker not initialized. Provide config_path.")
    
    def sync_data(self):
        """Full sync workflow: pull, validate, track, push"""
        if self.tracker:
            self.tracker.sync_data()
        else:
            print("❌ DVC tracker not initialized. Provide config_path.")
    
    def pull_data(self):
        """Pull latest data from remote"""
        if self.tracker:
            self.tracker.pull()
        else:
            print("❌ DVC tracker not initialized. Provide config_path.")
    
    def push_data(self):
        """Push data to remote"""
        if self.tracker:
            self.tracker.push()
        else:
            print("❌ DVC tracker not initialized. Provide config_path.")


class MoonExperimentTracker:
    """
    Experiment tracking wrapper using MLflow.
    Simplifies logging parameters, metrics, and LLM traces.
    """
    
    def __init__(self, tracking_uri: Optional[str] = None, experiment_name: Optional[str] = None):
        """
        Initialize experiment tracker.
        
        Args:
            tracking_uri: MLflow tracking server URI
            experiment_name: Name of the experiment
        """
        uri = tracking_uri or YantraConfig.MLFLOW_CONFIG["tracking_uri"]
        exp_name = experiment_name or YantraConfig.MLFLOW_CONFIG["experiment_name"]
        
        self.tracker = MLflowTracker(uri, exp_name)
        self.active_run = None
        print(f"✅ MLflow tracker initialized: {uri} - {exp_name}")
    
    def start_experiment(self, run_name: str,  nested: bool = False):
        """Start a new experiment run"""
        import mlflow
        self.active_run = mlflow.start_run(run_name=run_name, nested=nested)
        print(f"🚀 Started experiment run: {run_name}")
        return self.active_run
    
    def log_params(self, params: Dict[str, Any]):
        """Log multiple parameters"""
        import mlflow
        for key, value in params.items():
            mlflow.log_param(key, value)
        print(f"📝 Logged {len(params)} parameters")
    
    def log_metrics(self, metrics: Dict[str, float], step: Optional[int] = None):
        """Log multiple metrics"""
        import mlflow
        for key, value in metrics.items():
            mlflow.log_metric(key, value, step=step)
        print(f"📊 Logged {len(metrics)} metrics")
    
    def log_llm_interaction(self, prompt: str, response: str, model_name: str):
        """Log LLM interaction (prompt + response)"""
        self.tracker.log_llm_trace(prompt, response, model_name)
        print(f"🤖 Logged LLM trace for model: {model_name}")
    
    def end_experiment(self):
        """End the current experiment run"""
        import mlflow
        mlflow.end_run()
        self.active_run = None
        print("✅ Experiment run ended")


class MoonQualityMonitor:
    """
    Quality monitoring wrapper using Evidently.
    Generates reports for text/LLM output quality.
    """
    
    def __init__(self, reports_dir: Optional[str] = None):
        """
        Initialize quality monitor.
        
        Args:
            reports_dir: Directory for saving reports
        """
        self.monitor = QualityMonitor()
        self.reports_dir = Path(reports_dir or YantraConfig.MONITORING_CONFIG["reports_dir"])
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        print(f"✅ Quality monitor initialized. Reports will be saved to: {self.reports_dir}")
    
    def generate_quality_report(
        self, 
        data: pd.DataFrame, 
        output_name: Optional[str] = None
    ) -> str:
        """
        Generate a quality report for LLM outputs.
        
        Args:
            data: DataFrame with 'response' column containing LLM outputs
            output_name: Custom output filename
            
        Returns:
            Path to the generated report
        """
        if output_name is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_name = f"quality_report_{timestamp}.html"
        
        output_path = self.reports_dir / output_name
        report_path = self.monitor.generate_report(data, str(output_path))
        
        print(f"📊 Quality report generated: {report_path}")
        return report_path


class MoonOrchestration:
    """
    Orchestration utilities using Prefect.
    Provides task decorators and workflow management.
    """
    
    @staticmethod
    def create_task(retries: Optional[int] = None):
        """
        Create a Prefect task decorator with default retries.
        
        Args:
            retries: Number of retries (defaults to config value)
            
        Returns:
            Task decorator
        """
        retry_count = retries or YantraConfig.PREFECT_CONFIG["default_retries"]
        return yantra_task(retries=retry_count)
    
    @staticmethod
    def task(func):
        """
        Simple task decorator using default config.
        
        Usage:
            @MoonOrchestration.task
            def my_function():
                pass
        """
        return yantra_task(
            retries=YantraConfig.PREFECT_CONFIG["default_retries"]
        )(func)


# Convenience class for unified access
class Yantra:
    """
    Unified interface to all Yantra components.
    Provides easy access to all MLOps tools.
    """
    
    def __init__(self):
        """Initialize all Yantra components"""
        YantraConfig.ensure_directories()
        
        self.versioning = MoonDataVersioning()
        self.experiments = MoonExperimentTracker()
        self.quality = MoonQualityMonitor()
        self.orchestration = MoonOrchestration
        
        print("🎉 Yantra MLOps suite initialized successfully!")
    
    def __repr__(self):
        return (
            "Yantra MLOps Suite\n"
            "- Data Versioning (DVC)\n"
            "- Experiment Tracking (MLflow)\n"
            "- Quality Monitoring (Evidently)\n"
            "- Orchestration (Prefect)"
        )
