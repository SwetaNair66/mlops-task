import argparse
import json
import logging
import sys
import time

import numpy as np
import pandas as pd
import yaml


def setup_logging(log_file):
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )


def load_config(config_path):
    try:
        with open(config_path) as f:
            config = yaml.safe_load(f)
    except FileNotFoundError:
        raise ValueError(f"Config file not found: {config_path}")
    except yaml.YAMLError as e:
        raise ValueError(f"Invalid YAML format: {e}")

    required = ["seed", "window", "version"]
    for field in required:
        if field not in config:
            raise ValueError(f"Missing required config field: '{field}'")

    return config


def load_dataset(input_path):
    try:
        df = pd.read_csv(input_path, quoting=3)
    except FileNotFoundError:
        raise ValueError(f"Input file not found: {input_path}")
    except Exception as e:
        raise ValueError(f"Invalid CSV format: {e}")

    if df.empty:
        raise ValueError("Input CSV is empty")

    if "close" not in df.columns:
        raise ValueError("Missing required column: 'close'")

    return df


def write_metrics(output_path, data):
    with open(output_path, "w") as f:
        json.dump(data, f, indent=2)


def main():
    # --- Parse CLI arguments ---
    parser = argparse.ArgumentParser()
    parser.add_argument("--input",    required=True)
    parser.add_argument("--config",   required=True)
    parser.add_argument("--output",   required=True)
    parser.add_argument("--log-file", required=True)
    args = parser.parse_args()

    setup_logging(args.log_file)
    logger = logging.getLogger(__name__)

    start_time = time.time()
    version = "unknown"

    try:
        logger.info("=== Job started ===")

        # Step 1: Load config
        config = load_config(args.config)
        version = config["version"]
        seed    = config["seed"]
        window  = config["window"]
        logger.info(f"Config loaded — version={version}, seed={seed}, window={window}")

        # Step 2: Set seed
        np.random.seed(seed)
        logger.info(f"Random seed set to {seed}")

        # Step 3: Load dataset
        df = load_dataset(args.input)
        logger.info(f"Dataset loaded — {len(df)} rows")

        # Step 4: Rolling mean
        df["rolling_mean"] = df["close"].rolling(window=window).mean()
        logger.info(f"Rolling mean computed with window={window}")

        # Step 5: Signal (exclude first window-1 NaN rows)
        df_valid = df.dropna(subset=["rolling_mean"]).copy()
        df_valid["signal"] = (df_valid["close"] > df_valid["rolling_mean"]).astype(int)
        logger.info("Signal generated (1 if close > rolling_mean, else 0)")

        # Step 6: Metrics
        rows_processed = len(df_valid)
        signal_rate    = round(float(df_valid["signal"].mean()), 4)
        latency_ms     = int((time.time() - start_time) * 1000)

        metrics = {
            "version":        version,
            "rows_processed": rows_processed,
            "metric":         "signal_rate",
            "value":          signal_rate,
            "latency_ms":     latency_ms,
            "seed":           seed,
            "status":         "success"
        }

        write_metrics(args.output, metrics)
        logger.info(f"Metrics — rows={rows_processed}, signal_rate={signal_rate}, latency_ms={latency_ms}")
        logger.info("=== Job completed successfully ===")

        print(json.dumps(metrics, indent=2))
        sys.exit(0)

    except Exception as e:
        latency_ms = int((time.time() - start_time) * 1000)
        logger.error(f"Job failed: {e}")

        error_metrics = {
            "version":       version,
            "status":        "error",
            "error_message": str(e)
        }
        write_metrics(args.output, error_metrics)
        print(json.dumps(error_metrics, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()