# src.moon.yantra_demo.py
"""
Demonstration of Yantra MLOps components.
Shows how to use Data Versioning, Experiment Tracking, Quality Monitoring, and Orchestration.
"""
import pandas as pd
import time
from pathlib import Path
from src.moon.yantra_implementation import Yantra, MoonOrchestration

# Initialize Yantra
yantra = Yantra()

@MoonOrchestration.task
def process_data(data_path: Path):
    """Simulate data processing task"""
    print(f"🔨 Processing data from {data_path}")
    # Simulate processing
    time.sleep(0.5)
    return pd.DataFrame({
        "input": ["What is Yantra?", "Tell me about the moon"],
        "response": [
            "Yantra is a powerful MLOps library.",
            "The moon is a celestial body orbiting Earth."
        ]
    })

def run_demo():
    print("\n" + "="*60)
    print("🚀 Yantra MLOps Demo")
    print("="*60)

    # 1. Data Versioning (DVC)
    print("\n📦 1. Data Versioning")
    # Note: This requires DVC config file to be present, skipping actual execution if not configured
    # yantra.versioning.pull_data()
    print("   (Skipping actual DVC commands as remote might not be configured)")
    print("   API available: yantra.versioning.pull_data(), .track_data(), .push_data()")

    # 2. Orchestration (Prefect)
    print("\n🎼 2. Orchestration")
    try:
        # Create dummy input file
        input_path = Path("data/input/raw.csv")
        input_path.parent.mkdir(parents=True, exist_ok=True)
        input_path.touch()
        
        # Run orchestrated task
        df = process_data(input_path)
        print("   ✅ Task completed successfully")
    except Exception as e:
        print(f"   ⚠️ Orchestration demo skipped (Prefect might need config): {e}")
        df = pd.DataFrame({
            "input": ["Mock input"], 
            "response": ["Mock response"]
        })

    # 3. Experiment Tracking (MLflow)
    print("\n🔬 3. Experiment Tracking")
    try:
        # Start experiment
        yantra.experiments.start_experiment("yantra-demo-run")
        
        # Log parameters
        yantra.experiments.log_params({
            "model_type": "demo-model",
            "batch_size": 32,
            "learning_rate": 0.001
        })
        
        # Log metrics
        yantra.experiments.log_metrics({
            "accuracy": 0.95,
            "latency_ms": 120
        })
        
        # Log LLM trace
        yantra.experiments.log_llm_interaction(
            prompt="What is Yantra?",
            response="Yantra is a powerful MLOps library.",
            model_name="gpt-4-demo"
        )
        
        # End experiment
        yantra.experiments.end_experiment()
    except Exception as e:
        print(f"   ⚠️ Experiment tracking demo skipped (MLflow server might not be running): {e}")

    # 4. Quality Monitoring (Evidently)
    print("\n📊 4. Quality Monitoring")
    try:
        # Generate report
        report_path = yantra.quality.generate_quality_report(
            data=df,
            output_name="demo_quality_report.html"
        )
        print(f"   ✅ Report generated at: {report_path}")
    except Exception as e:
        print(f"   ⚠️ Quality monitoring demo skipped: {e}")

    print("\n" + "="*60)
    print("✨ Demo Completed")
    print("="*60)

if __name__ == "__main__":
    run_demo()
