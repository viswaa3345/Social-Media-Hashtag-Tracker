"""
PySpark processor for hashtag analysis with Web UI
"""
import os
os.environ['PYSPARK_PYTHON'] = 'python'
os.environ['PYSPARK_DRIVER_PYTHON'] = 'python'

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, explode, lower, sum as spark_sum, count, avg, countDistinct
import pandas as pd

class SparkHashtagProcessor:
    def __init__(self):
        self.spark = None
        self._initialize_spark()
    
    def _initialize_spark(self):
        """Initialize Spark session with Web UI"""
        try:
            self.spark = SparkSession.builder \
                .appName("Hashtag Tracker Analysis") \
                .master("local[*]") \
                .config("spark.ui.port", "4040") \
                .config("spark.driver.memory", "2g") \
                .config("spark.executor.memory", "2g") \
                .config("spark.sql.adaptive.enabled", "true") \
                .getOrCreate()
            
            # Set log level
            self.spark.sparkContext.setLogLevel("WARN")
            print(f"✓ Spark Web UI available at: http://localhost:4040")
        except Exception as e:
            print(f"✗ Error initializing Spark: {e}")
            self.spark = None
    
    def process_hashtags(self, data_list):
        """Process hashtags using PySpark"""
        if not self.spark:
            print("Spark not initialized, falling back to Pandas")
            return None
        
        try:
            # Create Spark DataFrame
            df = self.spark.createDataFrame(data_list)
            
            # Explode hashtags and calculate metrics
            hashtag_df = df.select(
                col("post_id"),
                explode(col("hashtags")).alias("hashtag"),
                col("platform"),
                col("timestamp"),
                col("location.country").alias("country"),
                col("engagement_metrics.likes").alias("likes"),
                col("engagement_metrics.shares").alias("shares"),
                col("engagement_metrics.comments").alias("comments"),
                col("engagement_metrics.views").alias("views")
            )
            
            # Calculate trending metrics
            trending = hashtag_df.groupBy(lower(col("hashtag")).alias("hashtag")) \
                .agg(
                    count("*").alias("post_count"),
                    spark_sum("likes").alias("total_likes"),
                    spark_sum("shares").alias("total_shares"),
                    spark_sum("comments").alias("total_comments"),
                    spark_sum("views").alias("total_views"),
                    countDistinct("country").alias("country_count")
                ) \
                .orderBy(col("post_count").desc()) \
                .limit(20)
            
            # Convert to Pandas for easier handling
            result = trending.toPandas()
            return result
            
        except Exception as e:
            print(f"Error in Spark processing: {e}")
            return None
    
    def stop(self):
        """Stop Spark session"""
        if self.spark:
            self.spark.stop()
            print("✓ Spark session stopped")

# Global Spark processor instance
_spark_processor = None

def get_spark_processor():
    """Get or create Spark processor instance"""
    global _spark_processor
    if _spark_processor is None:
        _spark_processor = SparkHashtagProcessor()
    return _spark_processor

def stop_spark():
    """Stop Spark processor"""
    global _spark_processor
    if _spark_processor:
        _spark_processor.stop()
        _spark_processor = None
