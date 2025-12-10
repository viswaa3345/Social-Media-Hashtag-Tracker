"""
Standalone Apache Spark Application for Hashtag Analysis
This runs a real Spark context with Web UI available at http://localhost:4040
"""
import os
import json
import time
from datetime import datetime
from pyspark import SparkConf, SparkContext
from pyspark.sql import SparkSession, SQLContext
from pyspark.sql.functions import explode, col, count, avg, sum as spark_sum, regexp_extract, lower
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, TimestampType

def create_spark_session():
    """Create and configure Spark session"""
    print("=" * 80)
    print("HASHTAG TRACKER - APACHE SPARK APPLICATION")
    print("=" * 80)
    print("\n🔧 Initializing Spark Session...")
    
    try:
        from pyspark import SparkConf, SparkContext
        
        # Create configuration
        conf = SparkConf() \
            .setAppName("HashtagTrackerSparkApp") \
            .setMaster("local[*]") \
            .set("spark.ui.port", "4040") \
            .set("spark.driver.host", "127.0.0.1") \
            .set("spark.driver.bindAddress", "127.0.0.1") \
            .set("spark.sql.shuffle.partitions", "4") \
            .set("spark.driver.memory", "2g")
        
        # Create Spark context first
        sc = SparkContext(conf=conf)
        sc.setLogLevel("WARN")
        
        # Then create SQL context
        from pyspark.sql import SQLContext
        spark = SQLContext(sc).sparkSession
        
        print(f"✓ Spark Session created successfully!")
        print(f"✓ Application Name: {sc.appName}")
        print(f"✓ Spark Version: {sc.version}")
        print(f"✓ Master: {sc.master}")
        print(f"\n🌐 Spark Web UI: http://localhost:4040")
        print("=" * 80)
        
        return spark
        
    except Exception as e:
        print(f"❌ Failed to create Spark session: {e}")
        print("\n⚠️  This might be due to:")
        print("   - Java version incompatibility (need Java 8 or 11)")
        print("   - PySpark version issue")
        print("   - Port 4040 already in use")
        raise

def load_data(spark, file_path):
    """Load JSON data using Spark"""
    print(f"\n📂 Loading data from: {file_path}")
    
    # Read JSON data
    df = spark.read.json(file_path)
    
    print(f"✓ Loaded {df.count()} records")
    print(f"✓ Schema:")
    df.printSchema()
    
    return df

def extract_hashtags(df):
    """Extract hashtags from text using Spark SQL"""
    print("\n🔍 Extracting hashtags...")
    
    # Register temp view
    df.createOrReplaceTempView("posts")
    
    # Extract hashtags using SQL
    hashtags_df = df.selectExpr(
        "regexp_extract_all(text, '#([A-Za-z0-9_]+)', 1) as hashtags",
        "platform",
        "timestamp",
        "engagement_score",
        "country"
    )
    
    # Explode hashtags array
    hashtags_exploded = hashtags_df \
        .select(explode(col("hashtags")).alias("hashtag"), 
                "platform", "timestamp", "engagement_score", "country") \
        .filter(col("hashtag") != "")
    
    print(f"✓ Extracted {hashtags_exploded.count()} hashtag instances")
    
    return hashtags_exploded

def calculate_trending(hashtags_df):
    """Calculate trending hashtags with Spark aggregations"""
    print("\n📊 Calculating trending metrics...")
    
    # Calculate metrics
    trending = hashtags_df.groupBy("hashtag") \
        .agg(
            count("*").alias("frequency"),
            spark_sum("engagement_score").alias("total_engagement"),
            avg("engagement_score").alias("avg_engagement"),
            count(col("platform")).alias("reach")
        ) \
        .withColumn("impact_score", 
                   col("frequency") * col("avg_engagement") * col("reach") / 1000) \
        .orderBy(col("impact_score").desc()) \
        .limit(20)
    
    print("✓ Top 20 Trending Hashtags:")
    print("-" * 80)
    trending.show(20, truncate=False)
    
    return trending

def platform_analysis(hashtags_df):
    """Analyze hashtag distribution by platform"""
    print("\n📱 Analyzing platform distribution...")
    
    platform_stats = hashtags_df.groupBy("platform") \
        .agg(
            count("*").alias("hashtag_count"),
            avg("engagement_score").alias("avg_engagement")
        ) \
        .orderBy(col("hashtag_count").desc())
    
    print("✓ Platform Statistics:")
    print("-" * 80)
    platform_stats.show(truncate=False)
    
    return platform_stats

def country_analysis(hashtags_df):
    """Analyze hashtag distribution by country"""
    print("\n🌍 Analyzing geographic distribution...")
    
    country_stats = hashtags_df.groupBy("country") \
        .agg(
            count("*").alias("hashtag_count"),
            avg("engagement_score").alias("avg_engagement")
        ) \
        .orderBy(col("hashtag_count").desc()) \
        .limit(10)
    
    print("✓ Top 10 Countries:")
    print("-" * 80)
    country_stats.show(truncate=False)
    
    return country_stats

def save_results(trending_df, platform_df, country_df, output_dir="output"):
    """Save analysis results"""
    print(f"\n💾 Saving results to {output_dir}/...")
    
    os.makedirs(output_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Save as CSV
    trending_df.coalesce(1).write \
        .mode("overwrite") \
        .option("header", "true") \
        .csv(f"{output_dir}/trending_{timestamp}.csv")
    
    platform_df.coalesce(1).write \
        .mode("overwrite") \
        .option("header", "true") \
        .csv(f"{output_dir}/platform_{timestamp}.csv")
    
    country_df.coalesce(1).write \
        .mode("overwrite") \
        .option("header", "true") \
        .csv(f"{output_dir}/country_{timestamp}.csv")
    
    print("✓ Results saved successfully!")

def run_spark_analysis(data_file="data/twitter_posts.json"):
    """Main Spark analysis pipeline"""
    spark = None
    
    try:
        # Create Spark session
        spark = create_spark_session()
        
        # Load data
        df = load_data(spark, data_file)
        
        # Extract hashtags
        hashtags_df = extract_hashtags(df)
        
        # Cache for performance
        hashtags_df.cache()
        
        # Calculate trending
        trending_df = calculate_trending(hashtags_df)
        
        # Platform analysis
        platform_df = platform_analysis(hashtags_df)
        
        # Country analysis
        country_df = country_analysis(hashtags_df)
        
        # Save results
        save_results(trending_df, platform_df, country_df)
        
        print("\n" + "=" * 80)
        print("✅ Analysis completed successfully!")
        print("=" * 80)
        print("\n🌐 Spark Web UI is still available at: http://localhost:4040")
        print("📊 Open your browser to view detailed job metrics and stages")
        print("\nPress Ctrl+C to stop the Spark application and close the Web UI")
        print("=" * 80)
        
        # Keep the application running so Web UI stays available
        try:
            while True:
                time.sleep(10)
        except KeyboardInterrupt:
            print("\n\n⏹️  Stopping Spark application...")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        if spark:
            print("\n🔌 Shutting down Spark Session...")
            spark.stop()
            print("✓ Spark Session stopped")
            print("=" * 80)

if __name__ == "__main__":
    import sys
    
    # Get data file from command line or use default
    data_file = sys.argv[1] if len(sys.argv) > 1 else "data/twitter_posts.json"
    
    # Check if file exists
    if not os.path.exists(data_file):
        print(f"❌ Error: Data file not found: {data_file}")
        print("\nAvailable sample files:")
        if os.path.exists("data"):
            for f in os.listdir("data"):
                if f.endswith(".json"):
                    print(f"  - data/{f}")
        sys.exit(1)
    
    # Run the analysis
    run_spark_analysis(data_file)
