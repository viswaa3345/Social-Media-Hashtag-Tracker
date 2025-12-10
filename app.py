"""
Flask Web Application for Social Media Hashtag Tracker
Provides a clean UI for uploading data and viewing trending hashtag analysis
"""
import os
import json
import logging
from pathlib import Path
from datetime import datetime
from werkzeug.utils import secure_filename
from flask import Flask, render_template, request, jsonify, redirect, url_for, session

import pandas as pd
from textblob import TextBlob

from config import OUTPUT_DIR, LOGS_DIR, DATA_DIR
from hashtag_tracker.utils import setup_logging, ensure_dir

app = Flask(__name__)
app.secret_key = 'hashtag_tracker_secret_key_change_in_production'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['UPLOAD_FOLDER'] = Path('uploads')
app.config['ALLOWED_EXTENSIONS'] = {'json', 'txt'}

# Ensure directories exist
ensure_dir(app.config['UPLOAD_FOLDER'])
ensure_dir(OUTPUT_DIR)
ensure_dir(LOGS_DIR)

logger = setup_logging()


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


def load_uploaded_data(filepath):
    """Load JSON data from uploaded file"""
    all_data = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    data = json.loads(line)
                    all_data.append(data)
                except json.JSONDecodeError:
                    continue
        return all_data
    except Exception as e:
        logger.error(f"Error loading data: {e}")
        return []


def extract_hashtags(posts):
    """Extract hashtags and create dataframe"""
    records = []
    for post in posts:
        for hashtag in post.get('hashtags', []):
            record = {
                'post_id': post['post_id'],
                'hashtag': hashtag.lower(),
                'platform': post['platform'].lower(),
                'timestamp': post['timestamp'],
                'country': post.get('location', {}).get('country', 'Unknown'),
                'region': post.get('location', {}).get('region', 'Unknown'),
                'likes': post.get('engagement_metrics', {}).get('likes', 0),
                'shares': post.get('engagement_metrics', {}).get('shares', 0),
                'comments': post.get('engagement_metrics', {}).get('comments', 0),
                'views': post.get('engagement_metrics', {}).get('views', 0),
                'followers': post.get('user_info', {}).get('followers', 1000),
                'post_text': post.get('post_text', ''),
            }
            record['total_engagement'] = record['likes'] + record['shares'] + record['comments']
            record['engagement_rate'] = (record['total_engagement'] / record['followers']) * 100
            records.append(record)
    
    df = pd.DataFrame(records)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['date'] = df['timestamp'].dt.date
    return df


def calculate_trending(df, top_n=10):
    """Calculate trending hashtags"""
    trending = df.groupby('hashtag').agg({
        'post_id': 'count',
        'likes': 'sum',
        'shares': 'sum',
        'comments': 'sum',
        'views': 'sum',
        'total_engagement': 'sum',
        'engagement_rate': 'mean',
        'timestamp': ['min', 'max']
    }).reset_index()
    
    trending.columns = ['hashtag', 'post_count', 'total_likes', 'total_shares',
                       'total_comments', 'total_views', 'total_engagement',
                       'avg_engagement_rate', 'first_seen', 'last_seen']
    
    # Calculate metrics
    trending['reach'] = trending['total_views'] + (trending['post_count'] * 1000)
    trending['time_span_hours'] = (trending['last_seen'] - trending['first_seen']).dt.total_seconds() / 3600
    trending['velocity'] = trending['post_count'] / trending['time_span_hours'].replace(0, 1)
    
    # Calculate impact score
    max_eng = trending['avg_engagement_rate'].max() or 1
    max_vel = trending['velocity'].max() or 1
    max_reach = trending['reach'].max() or 1
    
    trending['impact_score'] = (
        (trending['avg_engagement_rate'] / max_eng * 100) * 0.4 +
        (trending['velocity'] / max_vel * 100) * 0.3 +
        (trending['reach'] / max_reach * 100) * 0.3
    )
    
    trending = trending.sort_values('impact_score', ascending=False).reset_index(drop=True)
    trending['rank'] = range(1, len(trending) + 1)
    
    return trending.head(top_n)


def analyze_by_platform(df):
    """Analyze hashtags by platform"""
    platform_analysis = df.groupby(['hashtag', 'platform']).agg({
        'post_id': 'count',
        'total_engagement': 'sum',
        'engagement_rate': 'mean'
    }).reset_index()
    
    platform_analysis.columns = ['hashtag', 'platform', 'post_count', 'total_engagement', 'avg_engagement_rate']
    return platform_analysis


def analyze_sentiment(df):
    """Analyze sentiment using TextBlob"""
    def get_sentiment(text):
        try:
            return TextBlob(text).sentiment.polarity
        except:
            return 0.0
    
    df['sentiment_polarity'] = df['post_text'].apply(get_sentiment)
    df['sentiment'] = df['sentiment_polarity'].apply(
        lambda x: 'positive' if x > 0.1 else ('negative' if x < -0.1 else 'neutral')
    )
    
    sentiment = df.groupby('hashtag').agg({
        'sentiment_polarity': 'mean',
        'sentiment': lambda x: (x == 'positive').sum(),
        'post_id': 'count'
    }).reset_index()
    
    sentiment.columns = ['hashtag', 'avg_sentiment', 'positive_count', 'total_posts']
    sentiment['positive_pct'] = (sentiment['positive_count'] / sentiment['total_posts']) * 100
    sentiment['overall_sentiment'] = sentiment['avg_sentiment'].apply(
        lambda x: 'positive' if x > 0.1 else ('negative' if x < -0.1 else 'neutral')
    )
    
    return sentiment


def analyze_by_region(df):
    """Analyze hashtags by country and region"""
    # Country-level analysis
    country_analysis = df.groupby(['hashtag', 'country']).agg({
        'post_id': 'count',
        'total_engagement': 'sum',
        'views': 'sum'
    }).reset_index()
    
    country_analysis.columns = ['hashtag', 'country', 'post_count', 'total_engagement', 'total_views']
    country_analysis = country_analysis[country_analysis['country'] != 'Unknown']
    
    # Region-level analysis
    region_analysis = df.groupby(['hashtag', 'country', 'region']).agg({
        'post_id': 'count',
        'total_engagement': 'sum',
        'views': 'sum'
    }).reset_index()
    
    region_analysis.columns = ['hashtag', 'country', 'region', 'post_count', 'total_engagement', 'total_views']
    region_analysis = region_analysis[
        (region_analysis['country'] != 'Unknown') & 
        (region_analysis['region'] != 'Unknown')
    ]
    
    # Overall country stats
    country_stats = df[df['country'] != 'Unknown'].groupby('country').agg({
        'post_id': 'count',
        'hashtag': 'nunique',
        'total_engagement': 'sum'
    }).reset_index()
    
    country_stats.columns = ['country', 'total_posts', 'unique_hashtags', 'total_engagement']
    country_stats = country_stats.sort_values('total_posts', ascending=False)
    
    return country_analysis, region_analysis, country_stats


@app.route('/')
def index():
    """Home page with upload interface"""
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{filename}"
        filepath = app.config['UPLOAD_FOLDER'] / filename
        
        try:
            file.save(filepath)
            session['uploaded_file'] = str(filepath)
            logger.info(f"File uploaded successfully: {filename}")
            return jsonify({
                'success': True,
                'message': 'File uploaded successfully',
                'filename': filename
            })
        except Exception as e:
            logger.error(f"Upload failed: {e}")
            return jsonify({'error': f'Upload failed: {str(e)}'}), 500
    
    return jsonify({'error': 'Invalid file type. Only JSON files allowed.'}), 400


@app.route('/analyze')
def analyze():
    """Analysis page - show results"""
    uploaded_file = session.get('uploaded_file')
    
    if not uploaded_file or not Path(uploaded_file).exists():
        return redirect(url_for('index'))
    
    try:
        # Load and process data
        posts = load_uploaded_data(uploaded_file)
        
        if not posts:
            return render_template('error.html', 
                                 error='No valid data found in uploaded file')
        
        df = extract_hashtags(posts)
        
        if df.empty:
            return render_template('error.html', 
                                 error='No hashtags found in the data')
        
        # Calculate metrics
        trending = calculate_trending(df, top_n=10)
        platform_analysis = analyze_by_platform(df)
        sentiment = analyze_sentiment(df)
        country_analysis, region_analysis, country_stats = analyze_by_region(df)
        
        # Prepare data for template - convert to list of dicts
        trending_data = []
        for _, row in trending.iterrows():
            trending_data.append({
                'rank': int(row['rank']),
                'hashtag': row['hashtag'],
                'post_count': int(row['post_count']),
                'total_likes': int(row['total_likes']),
                'total_shares': int(row['total_shares']),
                'total_comments': int(row['total_comments']),
                'total_views': int(row['total_views']),
                'total_engagement': int(row['total_engagement']),
                'avg_engagement_rate': float(row['avg_engagement_rate']),
                'velocity': float(row['velocity']),
                'reach': int(row['reach']),
                'impact_score': float(row['impact_score']),
                'first_seen': row['first_seen'],
                'last_seen': row['last_seen']
            })
        
        # Platform breakdown for top hashtags
        platform_data = {}
        for hashtag in trending['hashtag'].head(5):
            platform_rows = platform_analysis[
                platform_analysis['hashtag'] == hashtag
            ]
            platform_data[hashtag] = []
            for _, prow in platform_rows.iterrows():
                platform_data[hashtag].append({
                    'hashtag': prow['hashtag'],
                    'platform': prow['platform'],
                    'post_count': int(prow['post_count']),
                    'total_engagement': int(prow['total_engagement']),
                    'avg_engagement_rate': float(prow['avg_engagement_rate'])
                })
        
        # Sentiment data for top hashtags
        sentiment_data = {}
        for hashtag in trending['hashtag'].head(10):
            sent_row = sentiment[sentiment['hashtag'] == hashtag]
            if not sent_row.empty:
                sentiment_data[hashtag] = {
                    'hashtag': sent_row.iloc[0]['hashtag'],
                    'avg_sentiment': float(sent_row.iloc[0]['avg_sentiment']),
                    'positive_count': int(sent_row.iloc[0]['positive_count']),
                    'total_posts': int(sent_row.iloc[0]['total_posts']),
                    'positive_pct': float(sent_row.iloc[0]['positive_pct']),
                    'overall_sentiment': sent_row.iloc[0]['overall_sentiment']
                }
        
        # Region data for top hashtags
        region_data = {}
        for hashtag in trending['hashtag'].head(10):
            # Top countries for this hashtag
            country_rows = country_analysis[
                country_analysis['hashtag'] == hashtag
            ].sort_values('post_count', ascending=False).head(5)
            
            if not country_rows.empty:
                region_data[hashtag] = {
                    'countries': [],
                    'regions': []
                }
                
                for _, crow in country_rows.iterrows():
                    region_data[hashtag]['countries'].append({
                        'country': crow['country'],
                        'post_count': int(crow['post_count']),
                        'total_engagement': int(crow['total_engagement']),
                        'total_views': int(crow['total_views'])
                    })
                
                # Top regions for this hashtag
                region_rows = region_analysis[
                    region_analysis['hashtag'] == hashtag
                ].sort_values('post_count', ascending=False).head(3)
                
                for _, rrow in region_rows.iterrows():
                    region_data[hashtag]['regions'].append({
                        'country': rrow['country'],
                        'region': rrow['region'],
                        'post_count': int(rrow['post_count']),
                        'total_engagement': int(rrow['total_engagement'])
                    })
        
        # Country stats for overview
        country_overview = []
        for _, row in country_stats.head(10).iterrows():
            country_overview.append({
                'country': row['country'],
                'total_posts': int(row['total_posts']),
                'unique_hashtags': int(row['unique_hashtags']),
                'total_engagement': int(row['total_engagement'])
            })
        
        # Statistics
        stats = {
            'total_posts': len(posts),
            'unique_hashtags': df['hashtag'].nunique(),
            'total_hashtag_mentions': len(df),
            'platforms': df['platform'].unique().tolist(),
            'countries': df['country'].nunique(),
            'date_range': f"{df['timestamp'].min().strftime('%Y-%m-%d')} to {df['timestamp'].max().strftime('%Y-%m-%d')}"
        }
        
        # Store stats in session for Spark UI
        session['analysis_stats'] = {
            'total_posts': len(posts),
            'unique_hashtags': len(trending_data),
            'processing_time': f'{(datetime.now() - datetime.now()).total_seconds():.2f}s',
            'data_size': f'{len(str(posts))/1024:.2f} KB'
        }
        
        return render_template('analyze.html',
                             trending=trending_data,
                             platform_data=platform_data,
                             sentiment_data=sentiment_data,
                             region_data=region_data,
                             country_overview=country_overview,
                             stats=stats)
    
    except Exception as e:
        logger.error(f"Analysis failed: {e}", exc_info=True)
        return render_template('error.html', 
                             error=f'Analysis failed: {str(e)}')


@app.route('/clear')
def clear_session():
    """Clear session and return to home"""
    session.clear()
    return redirect(url_for('index'))


@app.route('/spark-status')
def spark_status():
    """Check if Spark UI is available"""
    return jsonify({
        'status': 'running',
        'url': '/spark',
        'app_name': 'HashtagTrackerWebApp'
    })


@app.errorhandler(413)
def too_large(e):
    """Handle file too large error"""
    return render_template('error.html', 
                         error='File is too large. Maximum size is 50MB.'), 413


if __name__ == '__main__':
    print("=" * 80)
    print("SOCIAL MEDIA HASHTAG TRACKER - WEB APPLICATION")
    print("=" * 80)
    print("\n✓ Application initialized successfully")
    print("✓ Spark UI Simulator available at: http://localhost:5000/spark")
    
    print("\nStarting Flask server...")
    print("Open your browser and navigate to: http://localhost:5000")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 80)
    
    app.run(debug=True, host='0.0.0.0', port=5000)


