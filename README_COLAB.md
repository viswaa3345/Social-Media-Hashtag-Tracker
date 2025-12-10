# Social Media Hashtag Tracker - Google Colab Setup

## Quick Start in Google Colab

1. **Upload the `hash` folder to Google Drive**
2. **Create a new Colab notebook**
3. **Run these commands in the first cell:**

```python
# Mount Google Drive
from google.colab import drive
drive.mount('/content/drive')

# Navigate to your project folder (adjust path as needed)
%cd /content/drive/MyDrive/hash

# Install dependencies
!pip install pandas numpy textblob matplotlib plotly pyyaml

# Download TextBlob corpora
import nltk
nltk.download('brown')
nltk.download('punkt')

# Run the analysis
!python main_pandas.py --enable-sentiment --verbose --top-n 10
```

## Alternative: Run directly in Colab cells

```python
# Import and run directly
import sys
sys.path.append('/content/drive/MyDrive/hash')

from main_pandas import main
import argparse

# Simulate command line arguments
sys.argv = ['main_pandas.py', '--enable-sentiment', '--verbose', '--top-n', '10']
main()
```

## Files Included

- **main_pandas.py**: Main analysis script (Pandas-based, no Spark needed)
- **config.py**: Configuration settings
- **requirements.txt**: Python dependencies
- **hashtag_tracker/**: Core analysis modules
  - `__init__.py`: Package initialization
  - `utils.py`: Utility functions
  - `data_processor.py`: Data processing (Pandas version)
  - `api_handler.py`: Data loading
  - `analyzer.py`: Trending analysis
  - `sentiment.py`: Sentiment analysis
- **data/**: Sample data files (13,000 posts)
  - `instagram_posts.json`
  - `twitter_posts.json`
  - `twitter_trending.json`

## Output Files

The analysis will create an `output/` folder with:
- `top_trending_YYYYMMDD_HHMMSS.csv`: Top trending hashtags
- `regional_analysis_YYYYMMDD_HHMMSS.csv`: Regional breakdown
- `sentiment_analysis_YYYYMMDD_HHMMSS.csv`: Sentiment scores
- `report_YYYYMMDD_HHMMSS.md`: Human-readable summary

## View Results in Colab

```python
import pandas as pd

# List output files
!ls output/

# Read and display top trending hashtags
df = pd.read_csv('output/top_trending_*.csv')
print(df)

# Display the markdown report
with open('output/report_*.md', 'r') as f:
    print(f.read())
```

## Notes for Google Colab

- **No PySpark needed**: Uses Pandas for better Colab compatibility
- **Pre-generated data**: 13,000 sample posts already included
- **Fast execution**: Should complete in 1-2 minutes
- **Visualization**: All charts will display inline in Colab
