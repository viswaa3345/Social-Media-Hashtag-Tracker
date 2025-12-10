"""
Main pipeline orchestrator for Social Media Hashtag Tracker (Pandas version)
A lightweight version using Pandas instead of PySpark for easier setup
"""
import argparse
import logging
import json
from pathlib import Path
from datetime import datetime
import pandas as pd
import numpy as np
from textblob import TextBlob

from config import OUTPUT_DIR, LOGS_DIR, DATA_DIR, ANALYSIS_CONFIG
from hashtag_tracker.utils import setup_logging, ensure_dir, create_markdown_table


logger = None


def parse_arguments():
    """Parse command-line arguments"""
    parser = argparse.ArgumentParser(
        description="Social Media Hashtag Tracker - Analyze trending hashtags"
    )
    
    parser.add_argument(
        "--data-dir",
        type=str,
        default=str(DATA_DIR),
        help="Directory containing input JSON data files"
    )
    
    parser.add_argument(
        "--output-dir",
        type=str,
        default=str(OUTPUT_DIR),
        help="Directory for output files"
    )
    
    parser.add_argument(
        "--top-n",
        type=int,
        default=10,
        help="Number of top hashtags to analyze"
    )
    
    parser.add_argument(
        "--enable-sentiment",
        action="store_true",
        help="Enable sentiment analysis"
    )
    
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )
    
    return parser.parse_args()


def load_data(data_dir):
    """Load all JSON data files"""
    logger.info(f"Loading data from {data_dir}...")
    
    all_data = []
    for json_file in Path(data_dir).glob("*.json"):
        logger.info(f"Reading {json_file.name}...")
        with open(json_file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    data = json.loads(line)
                    all_data.append(data)
                except:
                    pass
    
    logger.info(f"Loaded {len(all_data)} posts")
    return all_data


def extract_hashtags(posts):
    """Extract hashtags and create exploded dataframe"""
    logger.info("Extracting hashtags...")
    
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
    
    logger.info(f"Extracted {len(df)} hashtag records")
    return df


def calculate_trending(df, top_n=10):
    """Calculate trending hashtags"""
    logger.info("Calculating trending hashtags...")
    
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
    
    # Calculate reach and velocity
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


def analyze_by_region(df):
    """Analyze hashtags by region"""
    logger.info("Analyzing by region...")
    
    regional = df.groupby(['hashtag', 'country', 'region']).agg({
        'post_id': 'count',
        'total_engagement': 'sum',
        'engagement_rate': 'mean',
        'views': 'sum'
    }).reset_index()
    
    regional.columns = ['hashtag', 'country', 'region', 'post_count',
                       'total_engagement', 'avg_engagement_rate', 'total_views']
    
    regional['regional_popularity'] = (
        regional['post_count'] * 0.3 +
        regional['total_engagement'] * 0.4 +
        regional['total_views'] * 0.3
    )
    
    regional['regional_rank'] = regional.groupby('country')['regional_popularity'].rank(
        ascending=False, method='dense'
    )
    
    return regional


def analyze_sentiment(df):
    """Analyze sentiment using TextBlob"""
    logger.info("Analyzing sentiment...")
    
    def get_sentiment(text):
        try:
            return TextBlob(text).sentiment.polarity
        except:
            return 0.0
    
    df['sentiment_polarity'] = df['post_text'].apply(get_sentiment)
    df['sentiment'] = df['sentiment_polarity'].apply(
        lambda x: 'positive' if x > 0.1 else ('negative' if x < -0.1 else 'neutral')
    )
    
    # Aggregate by hashtag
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


def generate_report(trending_df, regional_df, sentiment_df, output_path):
    """Generate markdown report"""
    logger.info("Generating report...")
    
    report = f"# Social Media Hashtag Tracker Report\n\n"
    report += f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
    
    # Top trending
    report += "## Top 10 Trending Hashtags\n\n"
    headers = ['Rank', 'Hashtag', 'Posts', 'Engagement', 'Impact Score', 'Velocity']
    rows = []
    for _, row in trending_df.iterrows():
        rows.append([
            int(row['rank']),
            f"#{row['hashtag']}",
            int(row['post_count']),
            int(row['total_engagement']),
            f"{row['impact_score']:.2f}",
            f"{row['velocity']:.2f}"
        ])
    report += create_markdown_table(headers, rows)
    
    # Regional insights
    if regional_df is not None and not regional_df.empty:
        report += "\n## Regional Insights (Top Countries)\n\n"
        for country in regional_df['country'].unique()[:5]:
            report += f"### {country}\n\n"
            country_data = regional_df[
                (regional_df['country'] == country) & 
                (regional_df['regional_rank'] <= 3)
            ].sort_values('regional_rank')
            
            if not country_data.empty:
                headers = ['Rank', 'Hashtag', 'Posts', 'Engagement']
                rows = []
                for _, row in country_data.iterrows():
                    rows.append([
                        int(row['regional_rank']),
                        f"#{row['hashtag']}",
                        int(row['post_count']),
                        int(row['total_engagement'])
                    ])
                report += create_markdown_table(headers, rows)
                report += "\n"
    
    # Sentiment
    if sentiment_df is not None and not sentiment_df.empty:
        report += "## Sentiment Analysis\n\n"
        top_positive = sentiment_df.sort_values('avg_sentiment', ascending=False).head(5)
        
        report += "### Most Positive Hashtags\n\n"
        headers = ['Hashtag', 'Avg Sentiment', 'Positive %', 'Posts']
        rows = []
        for _, row in top_positive.iterrows():
            rows.append([
                f"#{row['hashtag']}",
                f"{row['avg_sentiment']:.3f}",
                f"{row['positive_pct']:.1f}%",
                int(row['total_posts'])
            ])
        report += create_markdown_table(headers, rows)
    
    report += "\n---\n*Generated by Social Media Hashtag Tracker (Pandas Edition)*\n"
    
    # Save
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    logger.info(f"Report saved to {output_path}")


def main():
    """Main execution"""
    global logger
    
    args = parse_arguments()
    logger = setup_logging()
    
    print("=" * 80)
    print("SOCIAL MEDIA HASHTAG TRACKER")
    print("=" * 80)
    print()
    
    try:
        # Load data
        print("Step 1: Loading data...")
        posts = load_data(args.data_dir)
        print(f"✓ Loaded {len(posts)} posts")
        
        # Extract hashtags
        print("\nStep 2: Extracting hashtags...")
        df = extract_hashtags(posts)
        print(f"✓ Extracted {len(df)} hashtag records")
        print(f"✓ Found {df['hashtag'].nunique()} unique hashtags")
        
        # Trending analysis
        print("\nStep 3: Analyzing trending hashtags...")
        trending = calculate_trending(df, args.top_n)
        print(f"✓ Calculated trending metrics for top {args.top_n} hashtags")
        
        # Regional analysis
        print("\nStep 4: Analyzing by region...")
        regional = analyze_by_region(df)
        print(f"✓ Analyzed {len(regional)} region-hashtag combinations")
        
        # Sentiment analysis
        sentiment = None
        if args.enable_sentiment:
            print("\nStep 5: Analyzing sentiment...")
            sentiment = analyze_sentiment(df)
            print(f"✓ Completed sentiment analysis for {len(sentiment)} hashtags")
        
        # Save results
        print("\nStep 6: Saving results...")
        output_dir = Path(args.output_dir)
        ensure_dir(output_dir)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        trending.to_csv(output_dir / f"top_trending_{timestamp}.csv", index=False)
        regional.to_csv(output_dir / f"regional_analysis_{timestamp}.csv", index=False)
        
        if sentiment is not None:
            sentiment.to_csv(output_dir / f"sentiment_analysis_{timestamp}.csv", index=False)
        
        # Generate report
        generate_report(trending, regional, sentiment, output_dir / f"report_{timestamp}.md")
        
        print(f"✓ Results saved to {output_dir}")
        
        # Display summary
        print("\n" + "=" * 80)
        print("ANALYSIS COMPLETE!")
        print("=" * 80)
        print(f"Total posts analyzed: {len(posts)}")
        print(f"Unique hashtags found: {df['hashtag'].nunique()}")
        print(f"Top trending hashtag: #{trending.iloc[0]['hashtag']}")
        print(f"\nOutput files:")
        print(f"  - top_trending_{timestamp}.csv")
        print(f"  - regional_analysis_{timestamp}.csv")
        if sentiment is not None:
            print(f"  - sentiment_analysis_{timestamp}.csv")
        print(f"  - report_{timestamp}.md")
        print("=" * 80)
        
        # Show top 5
        print("\nTop 5 Trending Hashtags:")
        print("-" * 80)
        for _, row in trending.head(5).iterrows():
            print(f"{int(row['rank']):2d}. #{row['hashtag']:20s} - "
                  f"{int(row['post_count']):5d} posts, "
                  f"Impact: {row['impact_score']:5.2f}")
        
    except Exception as e:
        logger.error(f"Pipeline failed: {e}", exc_info=True)
        print(f"\n✗ Error: {e}")
        raise


if __name__ == "__main__":
    main()
