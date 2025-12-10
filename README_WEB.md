# Hashtag Tracker Web Application

A modern web application for analyzing trending hashtags from social media data with beautiful UI/UX.

## Features

- 🎨 **Clean, Modern UI** - Intuitive interface with smooth animations
- 📤 **Easy Upload** - Drag & drop or click to upload JSON data files
- 📊 **Trending Analysis** - Discover top hashtags based on impact score
- 🌍 **Regional Insights** - See hashtag performance by location
- 😊 **Sentiment Analysis** - Understand emotional tone of hashtags
- 📱 **Platform Breakdown** - Compare performance across Twitter, Instagram, etc.
- 📈 **Detailed Metrics** - Engagement rate, velocity, reach, and more

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. (Optional) Download NLTK data for sentiment analysis:
```bash
python -m textblob.download_corpora
```

## Running the Web Application

### Quick Start

Simply run:
```bash
python app.py
```

Then open your browser to: **http://localhost:5000**

### Alternative: Using Flask CLI

```bash
set FLASK_APP=app.py
set FLASK_ENV=development
flask run
```

## Usage

1. **Home Page**: Click the upload button or drag & drop a JSON file
2. **Upload**: Select your social media data file (JSON format)
3. **Analysis**: View trending hashtags, metrics, and insights
4. **Reset**: Click "Reset" to start over with new data

## Data Format

Your JSON file should contain posts in this format (one JSON object per line):

```json
{
  "post_id": "12345",
  "platform": "twitter",
  "hashtags": ["AI", "MachineLearning"],
  "timestamp": "2025-11-27T10:00:00",
  "engagement_metrics": {
    "likes": 150,
    "shares": 45,
    "comments": 20,
    "views": 5000
  },
  "location": {
    "country": "USA",
    "region": "California"
  },
  "user_info": {
    "followers": 10000
  },
  "post_text": "Excited about AI trends!"
}
```

## Sample Data

Use the provided sample files in the `data/` directory:
- `twitter_posts.json`
- `instagram_posts.json`
- `twitter_trending.json`

## Command-Line Version

To use the original command-line version:

```bash
python main_pandas.py --data-dir ./data --output-dir ./output --top-n 10 --enable-sentiment
```

## Project Structure

```
hash/
├── app.py                      # Flask web application
├── main_pandas.py              # CLI version
├── config.py                   # Configuration
├── requirements.txt            # Dependencies
├── templates/                  # HTML templates
│   ├── base.html
│   ├── index.html              # Home/upload page
│   ├── analyze.html            # Results page
│   └── error.html              # Error page
├── static/
│   └── css/
│       └── style.css           # Styles
├── hashtag_tracker/            # Core modules
│   ├── analyzer.py
│   ├── api_handler.py
│   ├── data_processor.py
│   ├── sentiment.py
│   └── utils.py
├── data/                       # Sample data
├── uploads/                    # Uploaded files
└── output/                     # Generated reports
```

## Technologies

- **Backend**: Flask, Pandas, TextBlob
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Data Processing**: Pandas, NumPy
- **Sentiment Analysis**: TextBlob
- **Design**: Modern CSS with gradients, animations, responsive layout

## Features in Detail

### Impact Score Calculation
Combines three key metrics:
- **Engagement Rate** (40%): Likes, shares, comments relative to followers
- **Velocity** (30%): Posts per hour
- **Reach** (30%): Views + estimated reach

### Sentiment Analysis
Uses TextBlob to analyze post text:
- **Positive**: Sentiment > 0.1
- **Neutral**: -0.1 ≤ Sentiment ≤ 0.1
- **Negative**: Sentiment < -0.1

### Regional Analysis
Groups hashtags by country and region to show geographic trends.

### Platform Comparison
Breaks down hashtag usage across different social media platforms.

## Troubleshooting

**Unicode errors in console**: Set environment variable before running:
```powershell
$env:PYTHONIOENCODING = "utf-8"
python app.py
```

**Port already in use**: Change port in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

**File upload fails**: Check file size (max 50MB) and format (JSON)

## License

MIT License - feel free to use and modify!

## Support

For issues or questions, check the logs in the `logs/` directory.
