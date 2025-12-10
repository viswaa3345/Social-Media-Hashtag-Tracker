# 🚀 Spark Application for Hashtag Tracker

## Overview
This is a **real Apache Spark application** that processes social media data and provides a Web UI for monitoring jobs, stages, and performance metrics.

## Features
✅ Real Apache Spark with Web UI at **http://localhost:4040**  
✅ Distributed data processing using Spark SQL  
✅ Hashtag extraction and trending analysis  
✅ Platform and geographic distribution analysis  
✅ CSV export of results  
✅ Live monitoring through Spark Web UI  

## Quick Start

### Option 1: Using the Batch Script (Windows)
```bash
# Double-click run_spark.bat or run from terminal:
run_spark.bat
```

### Option 2: Using Python Directly
```bash
# Run with default data (Twitter posts)
python spark_app.py

# Run with specific data file
python spark_app.py data/instagram_posts.json

# Run with custom data
python spark_app.py path/to/your/data.json
```

## What Happens When You Run It

1. **Spark Session Initialization**
   - Creates a local Spark cluster
   - Starts Web UI on port 4040
   - Configures 2GB memory per executor

2. **Data Processing**
   - Loads JSON data into Spark DataFrame
   - Extracts hashtags using regex
   - Calculates trending metrics
   - Analyzes platform/country distribution

3. **Results Generation**
   - Displays top 20 trending hashtags
   - Shows platform statistics
   - Shows country statistics
   - Saves CSV files to `output/` directory

4. **Web UI Access**
   - Browse to **http://localhost:4040**
   - View jobs, stages, SQL queries
   - Monitor executors and storage
   - Check environment variables

## Spark Web UI Features

When you open **http://localhost:4040**, you can see:

- **Jobs Tab**: All Spark jobs and their status
- **Stages Tab**: Detailed stage execution metrics
- **Storage Tab**: Cached RDD/DataFrame information
- **Environment Tab**: Spark configuration and system properties
- **Executors Tab**: Executor metrics and resource usage
- **SQL Tab**: Executed SQL queries and their plans

## Example Output

```
================================================================================
HASHTAG TRACKER - APACHE SPARK APPLICATION
================================================================================

🔧 Initializing Spark Session...
✓ Spark Session created successfully!
✓ Application Name: HashtagTrackerSparkApp
✓ Spark Version: 3.5.3
✓ Master: local[*]

🌐 Spark Web UI: http://localhost:4040
================================================================================

📂 Loading data from: data/twitter_posts.json
✓ Loaded 150 records

🔍 Extracting hashtags...
✓ Extracted 450 hashtag instances

📊 Calculating trending metrics...
✓ Top 20 Trending Hashtags:
--------------------------------------------------------------------------------
+----------------+---------+------------------+------------------+-------+------------+
|hashtag         |frequency|total_engagement  |avg_engagement    |reach  |impact_score|
+----------------+---------+------------------+------------------+-------+------------+
|TechNews        |45       |4500.0            |100.0             |45     |202.5       |
|AI              |38       |3800.0            |100.0             |38     |144.4       |
...
```

## Stopping the Application

- Press **Ctrl+C** in the terminal
- The application will gracefully shut down
- Spark Web UI will become unavailable after shutdown

## Running Alongside Flask Web App

You can run **BOTH** applications simultaneously:

1. **Terminal 1**: Flask Web App
   ```bash
   python app.py
   # Runs on http://localhost:5000
   ```

2. **Terminal 2**: Spark Application
   ```bash
   python spark_app.py
   # Spark UI on http://localhost:4040
   ```

Now you can:
- Use the Flask web interface for easy data upload and visualization
- Click "Open Spark UI" button to monitor the Spark application
- See real-time processing metrics in Spark Web UI

## Data Format

The Spark application expects JSON data with this structure:

```json
{
  "text": "Check out this #TechNews about #AI",
  "platform": "twitter",
  "timestamp": "2025-11-27T10:00:00",
  "engagement_score": 100,
  "country": "US"
}
```

## Troubleshooting

### Port 4040 Already in Use
If you see "Service 'SparkUI' could not bind on port 4040":
- Another Spark application is running
- Stop the other application first
- Or Spark will automatically try port 4041

### Out of Memory
If you get memory errors:
- Reduce data size
- Or increase memory in `spark_app.py`:
  ```python
  .config("spark.driver.memory", "4g")
  .config("spark.executor.memory", "4g")
  ```

### Java Not Found
- PySpark requires Java 8 or 11
- Install Java JDK and set JAVA_HOME environment variable

## Advanced Usage

### Custom Spark Configuration
Edit `spark_app.py` to customize Spark settings:

```python
spark = SparkSession.builder \
    .appName("MyCustomApp") \
    .master("local[4]")  # Use 4 cores
    .config("spark.ui.port", "4040") \
    .config("spark.driver.memory", "4g") \
    .getOrCreate()
```

### Save to Different Format
Modify the `save_results()` function:

```python
# Save as Parquet (more efficient)
trending_df.write.mode("overwrite").parquet("output/trending.parquet")

# Save as JSON
trending_df.write.mode("overwrite").json("output/trending.json")
```

## Performance Tips

1. **Use caching** for DataFrames you access multiple times
2. **Adjust partitions** based on your data size
3. **Monitor the Web UI** to identify bottlenecks
4. **Use appropriate file formats** (Parquet is faster than CSV)

## Next Steps

- Explore the Spark Web UI while the application runs
- Modify `spark_app.py` to add custom analysis
- Scale up by changing master to standalone/cluster mode
- Integrate with your own data sources

---

**Need Help?**  
Check the Spark Web UI for detailed error messages and performance metrics!
