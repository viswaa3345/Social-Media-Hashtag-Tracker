@echo off
REM Standalone Spark Application Runner
REM This runs a real Apache Spark application with Web UI at localhost:4040

echo ================================================================================
echo HASHTAG TRACKER - SPARK APPLICATION LAUNCHER
echo ================================================================================
echo.
echo This will start a real Apache Spark application with Web UI
echo.
echo Options:
echo   1. Run with Twitter data (data/twitter_posts.json)
echo   2. Run with Instagram data (data/instagram_posts.json)
echo   3. Run with Twitter trending data (data/twitter_trending.json)
echo   4. Custom file path
echo.

set /p choice="Enter your choice (1-4): "

if "%choice%"=="1" (
    set datafile=data/twitter_posts.json
) else if "%choice%"=="2" (
    set datafile=data/instagram_posts.json
) else if "%choice%"=="3" (
    set datafile=data/twitter_trending.json
) else if "%choice%"=="4" (
    set /p datafile="Enter file path: "
) else (
    echo Invalid choice. Using default: data/twitter_posts.json
    set datafile=data/twitter_posts.json
)

echo.
echo Starting Spark application with: %datafile%
echo.
echo ================================================================================
echo.

python spark_app.py %datafile%

echo.
echo ================================================================================
echo Spark application has been stopped.
echo ================================================================================
pause
