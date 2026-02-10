# Quick Start Guide - Video Quality Analysis System

## Prerequisites Check

```bash
# Check Python version (need 3.8+)
python --version

# Check FFmpeg installation
ffmpeg -version

# Check dependencies
pip list | findstr "numpy scikit-learn joblib"
```

## Installation (5 minutes)

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Verify FFmpeg is in PATH
ffmpeg -version
```

## Basic Workflow

### Step 1: Process Your First Video (2 minutes)

```bash
# Process a video file
python process_video.py TS\test.ts -v

# Output: TS\test_report.json
```

**What you get:**
- Video metadata (codec, resolution, duration, bitrate)
- Quality issues detected (freezes, black frames, silence)
- Heuristic quality score (0-100)
- ML-ready features for training

### Step 2: Train AI Model (1 minute)

```bash
# Collect 10+ "good" quality videos first, then:
python train_qoe_model.py --reports-glob "good_videos\*_report.json" -v

# Output: qoe_iforest.joblib (trained model)
```

**What the model learns:**
- What "normal" video quality looks like for your content
- Patterns in clean, healthy streams
- Baseline for detecting anomalies

### Step 3: Score New Videos (<1 second)

```bash
# Score a single video
python score_report.py test_video_report.json --model qoe_iforest.joblib -v

# Or batch score multiple videos
python score_report.py "test_videos\**\*_report.json" --model qoe_iforest.joblib -v
```

**What you get:**
- AI-based anomaly scores per window
- Detected quality incidents (time ranges)
- Overall quality grade (EXCELLENT/GOOD/FAIR/POOR/CRITICAL)
- Top 10 worst moments

## Real Example - The Demo Video

```bash
# Example with test.ts:
Duration: 30.54 seconds
Format: MPEG-TS
Video: 720x576 @ 25fps (MPEG-2)
Audio: 48kHz stereo (MP2)

Results:
├── Heuristic Score: 100/100 (EXCELLENT)
├── Freezes: 0 events, 0.00s
├── Black Frames: 0 events, 0.00s
├── Silence: 0 events, 0.00s
├── AI Grade: EXCELLENT
└── Anomalies: 0/4 windows (0%)
```

## Understanding the Output

### Report Structure
```json
{
  "video_info": {
    "duration": 30.54,
    "format": "mpegts",
    "video": {"codec": "mpeg2video", "width": 720, "height": 576, "fps": 25},
    "audio": {"codec": "mp2", "sample_rate": 48000, "channels": 2}
  },
  "qoe_score": {
    "score": 100.0,
    "grade": "EXCELLENT"
  },
  "summary": {
    "freeze": {"count": 0, "total_duration": 0.0},
    "black": {"count": 0, "total_duration": 0.0},
    "silence": {"count": 0, "total_duration": 0.0}
  },
  "qoe_ai": {
    "overall": {
      "anomaly_percentage": 0.0,
      "grade": "EXCELLENT",
      "num_incidents": 0
    },
    "incidents": []
  }
}
```

### Quality Grades

| Grade | Score Range | Anomaly % | Meaning |
|-------|-------------|-----------|---------|
| EXCELLENT | 90-100 | <5% | Perfect or near-perfect quality |
| GOOD | 75-89 | 5-15% | Minor issues, acceptable |
| FAIR | 60-74 | 15-30% | Noticeable issues, needs attention |
| POOR | 40-59 | 30-50% | Significant quality problems |
| CRITICAL | 0-39 | >50% | Severe degradation, unusable |

## Common Commands

### Process multiple videos
```bash
# Process all TS files in a folder
for %f in (videos\*.ts) do python process_video.py "%f" -v
```

### Check model info
```bash
python -c "from joblib import load; m=load('qoe_iforest.joblib'); print(f'Model: {m}')"
```

### Custom window size (5-second windows)
```bash
python process_video.py video.ts --window-size 5.0 --hop-size 5.0 -v
```

### Adjust contamination for training
```bash
# If your "good" videos have ~5% anomalies
python train_qoe_model.py --reports-glob "good_videos\*_report.json" --contamination 0.05 -v
```

## Troubleshooting

### FFmpeg not found
```
Error: ffmpeg not found
Solution: Install FFmpeg and add to system PATH
Download: https://ffmpeg.org/download.html
```

### No window features
```
Error: This report has no window_features
Solution: Reprocess the video with process_video.py
```

### Model not found
```
Error: Model not found: qoe_iforest.joblib
Solution: Train a model first with train_qoe_model.py
```

### Unicode errors (Windows)
```
Error: UnicodeEncodeError
Solution: Already fixed in the code! If it persists:
  set PYTHONIOENCODING=utf-8
```

## Performance Tips

- **Processing Speed**: ~1-2x realtime (30s video = 30-60s to process)
- **Training Speed**: <10 seconds for 5,000 windows
- **Scoring Speed**: <1 second per report
- **Disk Space**: ~10KB per minute of video (JSON reports)

## Integration Examples

### Automated Quality Check Script
```bash
@echo off
echo Processing video quality...
python process_video.py %1 -v
python score_report.py %1_report.json --model qoe_model.joblib -v

if %ERRORLEVEL% EQU 0 (
    echo Quality check completed!
) else (
    echo Quality check failed!
    exit /b 1
)
```

### Batch Processing Script
```bash
@echo off
echo Batch processing all videos...
for %%f in (input\*.ts) do (
    echo Processing %%f
    python process_video.py "%%f" -v
)

echo Training model...
python train_qoe_model.py --reports-glob "input\*_report.json" -v

echo Scoring all videos...
python score_report.py "input\**\*_report.json" --model qoe_iforest.joblib -v

echo Done!
```

## What to Do Next

1. **Collect Training Data**
   - Gather 20-50 "good" videos
   - Process them all: `python process_video.py video.ts -v`
   - Train model: `python train_qoe_model.py --reports-glob "good_videos\*_report.json" -v`

2. **Test with Problem Videos**
   - Find videos with known issues
   - Process and score them
   - Verify the system catches the problems

3. **Set Up Monitoring**
   - Add to your video pipeline
   - Create alerts for POOR/CRITICAL grades
   - Log results to database

4. **Customize Thresholds**
   - Edit `video_detector.py` for different sensitivity
   - Adjust window sizes for your content
   - Tune contamination for your quality standards

## File Overview

```
SRT/
├── qoe_ai.py              - Core AI engine (Isolation Forest)
├── video_detector.py      - FFmpeg wrapper for detection
├── process_video.py       - Main processing script
├── train_qoe_model.py    - Model training
├── score_report.py       - Scoring script
├── requirements.txt      - Dependencies
├── README.md            - Full documentation
├── QUICK_START.md       - This file
└── DEMO_RESULTS.md      - Test results

Process: video.ts → process_video.py → report.json → train/score → results
```

## Support & Resources

- **Full Documentation**: See README.md
- **Demo Results**: See DEMO_RESULTS.md
- **FFmpeg Docs**: https://ffmpeg.org/documentation.html
- **Isolation Forest**: https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html

## Success Checklist

- [ ] Python 3.8+ installed
- [ ] FFmpeg in PATH and working
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Test video processed successfully
- [ ] Report JSON generated with window_features
- [ ] Model trained on good videos
- [ ] Test video scored with model
- [ ] Results reviewed and understood

---

**Ready to analyse your videos!** 🎬📊🤖

Start with: `python process_video.py your_video.ts -v`
