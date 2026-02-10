# Video Quality Analysis with AI

AI-powered video quality monitoring system that detects anomalies (freezes, black frames, silence) in video streams using machine learning. Specifically designed for SRT/TS contribution feeds and live streaming workflows.

## Features

- **FFmpeg-based Detection**: Detects freeze frames, black frames, and audio silence
- **Machine Learning**: Unsupervised anomaly detection using Isolation Forest
- **Windowed Analysis**: Analyzes video in 10-second windows with detailed features
- **Quality Scoring**: Provides both heuristic and AI-based quality scores
- **Incident Detection**: Groups consecutive anomalies into incidents
- **Timeline Analysis**: Identifies top worst moments in your video
- **Batch Processing**: Process and score multiple videos efficiently

## System Requirements

- **Python**: 3.8 or higher
- **FFmpeg**: Required for video analysis (must be in PATH)
- **FFprobe**: Comes with FFmpeg

## Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `numpy`: Numerical computations
- `scikit-learn`: Machine learning (Isolation Forest)
- `joblib`: Model serialization

### 2. Install FFmpeg

**Windows:**
- Download from [ffmpeg.org](https://ffmpeg.org/download.html)
- Extract and add `bin` folder to system PATH
- Verify: `ffmpeg -version` and `ffprobe -version`

**macOS:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt update
sudo apt install ffmpeg
```

## Quick Start

### Step 1: Analyse Video Files

Process your video files to generate quality reports:

```bash
python process_video.py input_video.ts -v
```

This creates `input_video_report.json` with:
- Video metadata (codec, resolution, bitrate, duration)
- Detected quality issues (freezes, black frames, silence)
- Heuristic QoE score (0-100)
- ML-ready window features (10-second intervals)

**Example output:**
```
Processing: input_video.ts
Step 1/3: Getting video information...
  Duration: 120.45s
  Format: mpegts
  Video: h264 1920x1080 @ 30.00fps
  Audio: aac 48000Hz 2ch

Step 2/3: Running quality detectors (this may take a while)...
  Detected 15 events

Quality Score: 82.50/100 (GOOD)
  Freezes: 3 (2.45s)
  Black frames: 1 (0.50s)
  Silence: 2 (1.20s)

Step 3/3: Extracting windowed features for ML...
  Created 13 windows with 11 features each

Report saved to: input_video_report.json
```

### Step 2: Train the AI Model

Train on "good" videos (mostly healthy streams):

```bash
python train_qoe_model.py --reports-glob "good_videos/**/*_report.json" -v
```

This creates `qoe_iforest.joblib` - a trained anomaly detection model that learns what "normal" looks like for your specific content and encoding style.

**Example output:**
```
Found 50 report files
Loading window features...
  Loaded: video1_report.json (120 windows)
  Loaded: video2_report.json (95 windows)
  ...

Total windows loaded: 5,840
Training Isolation Forest...
  n_estimators: 300
  contamination: 0.02
  Training shape: (5840, 11)

✓ Successfully trained model on 5840 windows with 11 features
✓ Model saved to: qoe_iforest.joblib
```

### Step 3: Score New Videos

Score a test video using the trained model:

```bash
python score_report.py test_video_report.json --model qoe_iforest.joblib -v
```

This updates the report with:
- Per-window anomaly scores
- Detected incidents (grouped anomalies)
- Top 10 worst moments
- AI-based quality grade

**Example output:**
```
Scoring: test_video_report.json
  Windows: 180
  Features: 11
  Anomaly windows: 12/180 (6.7%)
  Incidents: 2
  AI Grade: GOOD
  First incident: 45.2s - 75.0s (score: 0.384)
  ✓ Saved to: test_video_report.json
```

## Workflow

### For Training (Good Videos)

1. Collect "good" video samples (mostly healthy streams)
2. Process them:
   ```bash
   python process_video.py good_videos/stream1.ts -o good_videos/stream1_report.json -v
   python process_video.py good_videos/stream2.ts -o good_videos/stream2_report.json -v
   # ... process all good videos
   ```
3. Train the model:
   ```bash
   python train_qoe_model.py --reports-glob "good_videos/*_report.json" --contamination 0.02 -v
   ```

### For Testing (New Videos)

1. Process the test video:
   ```bash
   python process_video.py test_video.ts -v
   ```
2. Score it with the trained model:
   ```bash
   python score_report.py test_video_report.json --model qoe_iforest.joblib -v
   ```
3. Review the report JSON for detailed results

### Batch Scoring

Score multiple videos at once:

```bash
python score_report.py "test_videos/**/*_report.json" --model qoe_iforest.joblib -v
```

## Understanding the Output

### Report Structure

Each report JSON contains:

```json
{
  "file": "/path/to/video.ts",
  "video_info": {
    "duration": 120.5,
    "format": "mpegts",
    "video": {"codec": "h264", "width": 1920, "height": 1080, "fps": 30},
    "audio": {"codec": "aac", "sample_rate": 48000, "channels": 2}
  },
  "qoe_score": {
    "score": 85.3,
    "grade": "GOOD",
    "details": {...}
  },
  "summary": {
    "freeze": {"count": 3, "total_duration": 2.45, "events": [...]},
    "black": {"count": 1, "total_duration": 0.50, "events": [...]},
    "silence": {"count": 2, "total_duration": 1.20, "events": [...]}
  },
  "window_features": {
    "windows": [
      {"start": 0, "end": 10, "x": [...], "anomaly_score": 0.12, "is_anomaly": false},
      ...
    ]
  },
  "qoe_ai": {
    "overall": {
      "anomaly_windows": 12,
      "total_windows": 180,
      "anomaly_percentage": 6.67,
      "grade": "GOOD",
      "num_incidents": 2
    },
    "incidents": [
      {"start": 45.2, "end": 75.0, "max_anomaly_score": 0.384, "duration": 29.8}
    ],
    "top_windows": [...]
  }
}
```

### Quality Grades

**Heuristic Score (qoe_score):**
- 90-100: EXCELLENT
- 75-89: GOOD
- 60-74: FAIR
- 40-59: POOR
- 0-39: CRITICAL

**AI Grade (qoe_ai.overall.grade):**
- <5% anomaly windows: EXCELLENT
- 5-15%: GOOD
- 15-30%: FAIR
- 30-50%: POOR
- >50%: CRITICAL

### Feature Descriptions

Each 10-second window has 11 features:
1. `freeze_seconds`: Total freeze duration in window
2. `freeze_count`: Number of freeze events
3. `black_seconds`: Total black frame duration
4. `black_count`: Number of black frame events
5. `silence_seconds`: Total silence duration
6. `silence_count`: Number of silence events
7. `freeze_pct`: Percentage of window affected by freeze
8. `black_pct`: Percentage of window affected by black
9. `silence_pct`: Percentage of window affected by silence
10. `impair_seconds`: Total impairment time (all issues)
11. `impair_pct`: Percentage of window with any impairment

## Advanced Usage

### Custom Window Size

Analyse with 5-second windows instead of 10:

```bash
python process_video.py video.ts --window-size 5.0 --hop-size 5.0 -v
```

### Adjust Contamination

If your "good" training data has more anomalies (e.g., 5%):

```bash
python train_qoe_model.py --reports-glob "good_videos/*_report.json" --contamination 0.05 -v
```

### Custom Detection Thresholds

Modify `video_detector.py` `run_ffmpeg_detector()` parameters:
- `freeze_threshold`: Minimum freeze duration (default: 0.5s)
- `black_threshold`: Black detection sensitivity (default: 0.02)
- `silence_threshold`: Silence in dB (default: -50dB)

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Video Quality Analysis                    │
└─────────────────────────────────────────────────────────────┘

Input Video (TS/MP4)
        ↓
┌───────────────────┐
│  video_detector   │  FFmpeg-based detection
│  - freezedetect   │  Finds quality issues
│  - blackdetect    │
│  - silencedetect  │
└───────────────────┘
        ↓
    Events List
        ↓
┌───────────────────┐
│   qoe_ai.py       │  Windowed feature extraction
│ - 10s windows     │  Converts events → features
│ - 11 features     │
└───────────────────┘
        ↓
  Feature Matrix (X)
        ↓
┌───────────────────────────────────────────────────────┐
│              Isolation Forest Model                    │
│  Training: Learn "normal" patterns from good videos   │
│  Scoring: Detect anomalies in new videos              │
└───────────────────────────────────────────────────────┘
        ↓
 Anomaly Scores + Incidents
        ↓
    JSON Report
```

## Troubleshooting

### FFmpeg Not Found

**Error:** `ffmpeg not found. Please install FFmpeg and add it to PATH`

**Solution:**
- Install FFmpeg (see Installation section)
- Verify: `ffmpeg -version` in terminal
- On Windows, add FFmpeg `bin` folder to system PATH and restart terminal

### No Window Features

**Error:** `This report has no window_features`

**Solution:** Regenerate the report with `process_video.py`

### Model Not Found

**Error:** `Model not found: qoe_iforest.joblib`

**Solution:** Train the model first with `train_qoe_model.py`

### No Reports Found

**Error:** `No report.json files matched pattern`

**Solution:**
- Check glob pattern syntax
- Use forward slashes: `good_videos/**/*_report.json`
- Process videos first with `process_video.py`

## Use Cases

### Live Streaming QA
Monitor contribution feeds for encoder issues, network problems, and content quality.

### VOD Quality Control
Batch-analyse recorded content before publishing.

### Comparative Analysis
Compare encoding profiles, network conditions, or hardware setups.

### Automated Alerting
Integrate with monitoring systems to alert on quality degradation.

### Post-Production QC
Verify render quality and detect encoding artifacts.

## Performance

- **Processing**: ~1-2x realtime (120s video = 2-4 minutes)
- **Training**: <10 seconds for 5,000 windows
- **Scoring**: <1 second per report

## Limitations

- Requires FFmpeg (external dependency)
- Analysis is slower than realtime
- Model quality depends on training data
- Cannot distinguish network vs encoder issues from a file alone (would need packet-level data)

## Future Enhancements

- **FFprobe features**: Add bitrate, FPS irregularity, PTS jitter
- **Root cause analysis**: Classifier to distinguish network vs encoder issues
- **Real-time mode**: Live stream analysis
- **Web dashboard**: Visualize results with charts
- **Multi-model ensemble**: Combine multiple detectors

## Contributing

This is a reference implementation based on FFmpeg detection + Isolation Forest. Feel free to:
- Add more features (GOP structure, colour histogram, motion vectors)
- Experiment with other models (One-Class SVM, Autoencoder)
- Integrate with your monitoring pipeline

## License

MIT License - Free to use and modify

## Credits

Built for video quality monitoring of SRT contribution feeds. Uses:
- **FFmpeg**: Video analysis filters
- **scikit-learn**: Isolation Forest anomaly detection
- **NumPy**: Numerical computations

## Support

For issues or questions:
1. Check FFmpeg installation: `ffmpeg -version`
2. Verify Python version: `python --version` (3.8+)
3. Review error messages with `-v` flag for details
