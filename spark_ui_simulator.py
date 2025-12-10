"""
Simplified Spark UI Simulator for demonstration purposes
"""
from flask import Blueprint, render_template, session
import pandas as pd
from datetime import datetime

spark_ui = Blueprint('spark_ui', __name__, url_prefix='/spark')

@spark_ui.route('/')
def home():
    """Main Spark UI page showing job information"""
    # Get analysis stats from session if available
    stats = session.get('analysis_stats', {})
    return render_template('spark_ui.html', stats=stats)

@spark_ui.route('/jobs')
def jobs():
    """Show jobs page"""
    # Get analysis stats from session if available
    stats = session.get('analysis_stats', {})
    return render_template('spark_jobs.html', stats=stats)

@spark_ui.route('/stages')
def stages():
    """Show stages page"""
    return render_template('spark_stages.html')

@spark_ui.route('/storage')
def storage():
    """Show storage page"""
    return render_template('spark_storage.html')

@spark_ui.route('/environment')
def environment():
    """Show environment page"""
    import sys
    import platform
    env_info = {
        'python_version': sys.version,
        'platform': platform.platform(),
        'processor': platform.processor()
    }
    return render_template('spark_environment.html', env=env_info)

@spark_ui.route('/executors')
def executors():
    """Show executors page"""
    return render_template('spark_executors.html')
