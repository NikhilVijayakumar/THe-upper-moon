# src.moon.iris_demo.py
"""
Iris Classification Demo using Yantra MLOps.
Demonstrates:
1. Data Versioning (DVC) with real data
2. Experiment Tracking (MLflow) with Scikit-Learn
3. Quality Monitoring (Evidently) on predictions
4. Orchestration (Prefect) of the pipeline
"""
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import joblib

from src.moon.yantra_implementation import Yantra, MoonOrchestration
from src.moon.yantra_config import YantraConfig

# Initialize Yantra
yantra = Yantra()

@MoonOrchestration.task
def load_data(file_path: Path) -> pd.DataFrame:
    """Load data from CSV"""
    print(f"📂 Loading data from {file_path}")
    return pd.read_csv(file_path)

@MoonOrchestration.task
def train_model(train_df: pd.DataFrame):
    """Train a Random Forest model"""
    print("🚂 Training model...")
    X = train_df.drop("target", axis=1)
    y = train_df["target"]
    
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X, y)
    return model

@MoonOrchestration.task
def evaluate_model(model, test_df: pd.DataFrame):
    """Evaluate model and return metrics + predictions"""
    print("🧪 Evaluating model...")
    X_test = test_df.drop("target", axis=1)
    y_test = test_df["target"]
    
    preds = model.predict(X_test)
    acc = accuracy_score(y_test, preds)
    
    # Create dataframe for quality monitoring
    eval_df = X_test.copy()
    eval_df["target"] = y_test
    eval_df["prediction"] = preds
    
    return acc, eval_df

def run_iris_pipeline():
    print("\n" + "="*60)
    print("🌸 Iris Classification Pipeline with Yantra")
    print("="*60)

    # 1. Data Versioning
    print("\n📦 1. Data Versioning (DVC)")
    
    # Check if data exists
    raw_data_path = Path("data/raw/iris.csv")
    if not raw_data_path.exists():
        print(f"❌ Data file not found at {raw_data_path}")
        return

    # Track and Push Data (Demonstrating the full loop)
    # Note: This requires the MinIO container to be running (docker-compose up)
    try:
        print("   - Tracking data changes...")
        yantra.versioning.track_data()
        
        print("   - Pushing to MinIO (requires docker-compose)...")
        # We wrap this in try/except because it might fail if MinIO isn't reachable
        # or if git/dvc isn't fully initialized in the environment
        yantra.versioning.push_data()
        print("   ✅ Data versioned and pushed to remote")
    except Exception as e:
        print(f"   ⚠️ DVC Push skipped (MinIO might be down or DVC not init): {e}")

    # 2. Experiment Tracking & Orchestration
    print("\n🔬 2. Experiment Tracking & Orchestration")
    
    try:
        # Start MLflow run
        with yantra.experiments.start_experiment("iris-classification") as run:
            
            # Load Data
            df = load_data(raw_data_path)
            
            # Split Data (simulating processing)
            train_df, test_df = train_test_split(df, test_size=0.2, random_state=42)
            
            # Log params
            yantra.experiments.log_params({
                "model": "RandomForest",
                "n_estimators": 100,
                "data_size": len(df)
            })
            
            # Train
            model = train_model(train_df)
            
            # Evaluate
            accuracy, eval_results = evaluate_model(model, test_df)
            
            # Log metrics
            yantra.experiments.log_metrics({"accuracy": accuracy})
            print(f"   ✅ Model Accuracy: {accuracy:.4f}")
            
            # Log model (using MLflow native logging if available, else just artifact)
            # mlflow.sklearn.log_model(model, "model") 
            
            # 3. Quality Monitoring
            print("\n📊 3. Quality Monitoring (Evidently)")
            # Note: TextEvals are for text, for tabular we'd use different presets
            # But for this demo we'll just show the integration point
            
            # We can use a custom report or just log the predictions
            report_path = yantra.quality.generate_quality_report(
                data=eval_results.rename(columns={"prediction": "response"}), # Hack to reuse text report for demo
                output_name="iris_quality_report.html"
            )
            print(f"   ✅ Quality report generated at: {report_path}")

    except Exception as e:
        print(f"❌ Pipeline failed: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "="*60)
    print("✨ Pipeline Completed")
    print("="*60)

if __name__ == "__main__":
    run_iris_pipeline()
