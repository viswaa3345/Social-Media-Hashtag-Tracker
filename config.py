"""
Configuration module for Social Media Hashtag Tracker
"""
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent

# Data directories
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
LOGS_DIR = BASE_DIR / "logs"

# Spark configuration
SPARK_CONFIG = {
    "app_name": "SocialMediaHashtagTracker",
    "master": "local[*]",
    "driver_memory": "4g",
    "executor_memory": "4g",
    "shuffle_partitions": 200,
}

# API settings (mock data)
API_CONFIG = {
    "twitter_endpoint": "https://api.twitter.com/2/tweets",
    "instagram_endpoint": "https://graph.instagram.com/me/media",
    "rate_limit_delay": 1,  # seconds
    "max_retries": 3,
}

# Data processing
PROCESSING_CONFIG = {
    "batch_size": 1000,
    "hashtag_min_length": 2,
    "hashtag_max_length": 100,
    "time_windows": ["1 hour", "1 day", "7 days"],
}

# Analysis parameters
ANALYSIS_CONFIG = {
    "top_n_hashtags": 10,
    "min_engagement_threshold": 5,
    "impact_weights": {
        "engagement_rate": 0.4,
        "velocity": 0.3,
        "reach": 0.3,
    },
}

# Sentiment analysis
SENTIMENT_CONFIG = {
    "positive_threshold": 0.1,
    "negative_threshold": -0.1,
}

# Output formats
OUTPUT_CONFIG = {
    "parquet_partition_cols": ["date", "platform"],
    "csv_delimiter": ",",
    "json_indent": 2,
}

# Logging
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": LOGS_DIR / "hashtag_tracker.log",
}
