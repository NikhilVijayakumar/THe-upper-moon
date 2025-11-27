# Pravaha Implementation Guide

## Overview

This project demonstrates a complete implementation of the **Pravaha** library, which is a protocol-based API framework for building FastAPI applications with type-safe task routing and streaming support.

## Project Structure

```
src/moon/
├── config.py              # Task configuration and enums
├── bot_manager.py         # Real BotManager implementation
├── server.py              # FastAPI server application
├── client_demo.py         # Client demonstration
└── test/
    ├── test_config.py     # Shared config for tests
    ├── mock_bot_manager.py # Mock implementation for testing
    ├── test_non_streaming.py
    ├── test_streaming.py
    └── test_integration.py
```

## Components

### 1. Configuration (`config.py`)

Defines three enums for task classification:
- **UtilsType**: Synchronous utility tasks (get_version, health_check, etc.)
- **ApplicationType**: Streamable application tasks (chat, summarize, etc.)
- **ExecutionTarget**: Execution routing targets (local, cloud, hybrid)

### 2. Bot Manager (`bot_manager.py`)

Real implementation of `BotManagerProtocol`:
- `run()`: Handles synchronous utility tasks
- `stream_run()`: Handles async streaming application tasks

### 3. FastAPI Server (`server.py`)

Production-ready server using Pravaha's factory:
- Auto-generated endpoints from Pravaha
- Environment-based configuration
- Health check endpoint

### 4. Client Demo (`client_demo.py`)

Demonstrates how to consume the API:
- Non-streaming utility calls
- SSE streaming consumption
- Error handling

## Yantra MLOps Integration

This project integrates **Yantra**, a comprehensive MLOps library providing:

### Components

1. **Data Versioning (DVC)**
   - Wrapper around DVC for tracking data changes
   - Syncs data with remote storage (S3/MinIO)
   - `yantra.versioning.sync_data()`

2. **Experiment Tracking (MLflow)**
   - Wrapper around MLflow for experiment logging
   - Tracks parameters, metrics, and LLM traces
   - `yantra.experiments.log_llm_interaction()`

3. **Quality Monitoring (Evidently)**
   - Generates quality reports for LLM outputs
   - Monitors sentiment, text length, and other metrics
   - `yantra.quality.generate_quality_report()`

4. **Orchestration (Prefect)**
   - Task decorators for workflow management
   - Automatic retries and logging
   - `@MoonOrchestration.task`

### 5. Iris Pipeline Demo (`iris_demo.py`)

Demonstrates a full MLOps pipeline using real data:
- Loads data from `data/raw/iris.csv`
- Trains a Random Forest model
- Logs experiments to MLflow
- Generates data quality reports with Evidently

```bash
python -m src.moon.iris_demo
```

## Docker Support

The project includes a `Dockerfile` for containerized deployment.

### Build and Run

```bash
# Build image
docker build -t moon-app .

# Run container
docker run -p 8000:8000 moon-app
```

### Full Stack with Yantra

To run the full stack (App + MinIO + MLflow + Postgres + Prefect):

```bash
docker-compose up -d
```

## Usage

### 1. Install Dependencies

Make sure your virtual environment is activated, then:

```bash
pip install -r requirements.txt
```

### 2. Start the Server

```bash
python -m src.moon.server
```

The server will start on `http://localhost:8000`

### 3. Run the Client Demo

In a separate terminal:

```bash
python -m src.moon.client_demo
```

### 4. Run Tests

```bash
pytest src/moon/test/ -v
```

## API Endpoints

All endpoints are prefixed with `/api`:

### Non-Streaming Endpoints

- `POST /api/run/utility` - Execute utility tasks
  ```json
  {"task_name": "get_version"}
  ```

### Streaming Endpoints

- `POST /api/run/application/stream` - Execute streaming tasks (SSE)
  ```json
  {"task_name": "chat"}
  ```

### Enum Discovery

- `GET /api/enums/util-types` - List available utility tasks
- `GET /api/enums/application-types` - List available application tasks
- `GET /api/enums/execution-targets` - List execution targets

### Health

- `GET /health` - Health check endpoint

## Environment Variables

Configure the server using environment variables:

- `SERVER_HOST`: Server host (default: 0.0.0.0)
- `SERVER_PORT`: Server port (default: 8000)
- `SERVER_RELOAD`: Enable auto-reload (default: true)

## Key Features Demonstrated

✅ Protocol-based architecture with type safety
✅ Async streaming with Server-Sent Events (SSE)
✅ Auto-generated FastAPI endpoints
✅ Comprehensive test coverage
✅ Mock vs. Real implementations
✅ Client-server communication
✅ Error handling

---

**Built with Pravaha** 🚀
