# MLOps Batch Job - Task 0

## What this does
Loads OHLCV data, computes rolling mean on close price, generates a binary trading signal, and outputs structured metrics.

## Project Structure
```
mlops-task/
├── run.py
├── config.yaml
├── data.csv
├── requirements.txt
├── Dockerfile
├── metrics.json
├── run.log
└── README.md
```

## Local Run

### Install dependencies
```bash
pip install -r requirements.txt
```

### Run the script
```bash
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
```

## Docker

### Build
```bash
docker build -t mlops-task .
```

### Run
```bash
docker run --rm mlops-task
```

## Example metrics.json
```json
{
  "version": "v1",
  "rows_processed": 9996,
  "metric": "signal_rate",
  "value": 0.4991,
  "latency_ms": 72,
  "seed": 42,
  "status": "success"
}
```