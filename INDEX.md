# Video Quality Analysis System - Complete Index

## 🚀 Start Here

**New User?** → Read `QUICK_START.md` (5-minute setup)  
**Need Details?** → Read `README.md` (complete documentation)  
**Want Examples?** → Read `DEMO_RESULTS.md` (test results)  
**Executive Summary?** → Read `PROJECT_SUMMARY.md` (overview)

---

## 📂 Project Files

### Python Scripts (Executable)

| File | Purpose | Usage |
|------|---------|-------|
| `process_video.py` | Process videos and generate reports | `python process_video.py video.ts -v` |
| `train_qoe_model.py` | Train ML model on good videos | `python train_qoe_model.py --reports-glob "good_videos/*.json" -v` |
| `score_report.py` | Score videos with trained model | `python score_report.py report.json --model model.joblib -v` |

### Python Modules (Libraries)

| File | Purpose | Used By |
|------|---------|---------|
| `qoe_ai.py` | Core AI/ML engine (Isolation Forest) | All scripts |
| `video_detector.py` | FFmpeg wrapper for quality detection | `process_video.py` |

### Documentation

| File | Target Audience | Size |
|------|----------------|------|
| `README.md` | All users - comprehensive guide | 12 KB |
| `QUICK_START.md` | New users - fast setup | 7.5 KB |
| `DEMO_RESULTS.md` | Technical users - test analysis | 8.4 KB |
| `PROJECT_SUMMARY.md` | Management - executive overview | 10 KB |
| `INDEX.md` | Everyone - this file | You're here! |

### Configuration

| File | Purpose |
|------|---------|
| `requirements.txt` | Python dependencies (numpy, scikit-learn, joblib) |

### Test Data

| Location | Contents |
|----------|----------|
| `TS/test.ts` | Place your test video here |
| `TS/test_report.json` | Example quality report |

### Demo Results

| Location | Contents |
|----------|----------|
| `demo/qoe_model.joblib` | Trained ML model |
| `demo/good_videos/` | Training data (reports) |
| `demo/test_videos/` | Scored reports with AI analysis |

---

## 🎯 Common Tasks

### Task 1: Analyse a Single Video
```bash
# Process and generate report
python process_video.py your_video.ts -v

# Output: your_video_report.json
```
**Time**: 30-60 seconds for 30-second video  
**Read**: `QUICK_START.md` → "Step 1: Process Your First Video"

---

### Task 2: Train Your Own Model
```bash
# Step 1: Process 20+ good videos
python process_video.py good1.ts -v
python process_video.py good2.ts -v
# ... repeat for all good videos

# Step 2: Train model
python train_qoe_model.py --reports-glob "good_videos/*_report.json" -v

# Output: qoe_iforest.joblib
```
**Time**: <10 seconds for typical dataset  
**Read**: `README.md` → "Step 2: Train the AI Model"

---

### Task 3: Score New Videos with AI
```bash
# Score single video
python score_report.py video_report.json --model qoe_iforest.joblib -v

# Batch score multiple videos
python score_report.py "test_videos/**/*_report.json" --model qoe_iforest.joblib -v
```
**Time**: <1 second per report  
**Read**: `README.md` → "Step 3: Score New Videos"

---

## 📚 Documentation Guide

### For Different Roles

**Developer / Engineer**
1. Start: `QUICK_START.md` (technical setup)
2. Deep dive: `README.md` (architecture & API)
3. Example: `DEMO_RESULTS.md` (real test case)

**Manager / Product Owner**
1. Overview: `PROJECT_SUMMARY.md` (executive summary)
2. Results: `DEMO_RESULTS.md` (proof of concept)
3. Details: `README.md` → "Use Cases" section

**QA / Operations**
1. Setup: `QUICK_START.md` (installation)
2. Workflow: `README.md` → "Quick Start" section
3. Troubleshooting: `README.md` → "Troubleshooting" section

**Data Scientist**
1. ML details: `README.md` → "Architecture" section
2. Features: `qoe_ai.py` → `events_to_windows()` function
3. Model: `train_qoe_model.py` → `train_isolation_forest()` function

---

## 🔍 Finding Information

### "How do I..."

| Question | Answer Location |
|----------|----------------|
| Install the system? | `QUICK_START.md` → "Installation" |
| Process my first video? | `QUICK_START.md` → "Step 1" |
| Train a model? | `QUICK_START.md` → "Step 2" or `README.md` → "Train the Model" |
| Score videos? | `QUICK_START.md` → "Step 3" or `README.md` → "Score New Videos" |
| Understand the output? | `QUICK_START.md` → "Understanding the Output" |
| Fix FFmpeg errors? | `README.md` → "Troubleshooting" |
| Customize detection? | `README.md` → "Advanced Usage" |
| Integrate with my pipeline? | `README.md` → "Use Cases" |

### "What is..."

| Term | Definition Location |
|------|-------------------|
| Isolation Forest | `README.md` → "What you've got now" |
| Window features | `README.md` → "Feature Descriptions" |
| QoE score | `README.md` → "Quality Grades" |
| Anomaly score | `DEMO_RESULTS.md` → "AI-Based Analysis" |
| Contamination | `train_qoe_model.py` → docstring |

### "Where is..."

| Item | Location |
|------|----------|
| Test video | Place your video in `TS/test.ts` |
| Test results | `DEMO_RESULTS.md` |
| Trained model | `demo/qoe_model.joblib` |
| Code examples | `README.md` → "Quick Start" |
| API reference | Python files → docstrings |

---

## 🛠️ Troubleshooting Quick Links

| Error | Solution |
|-------|----------|
| "ffmpeg not found" | `README.md` → "Installation" → "Install FFmpeg" |
| "No window features" | `README.md` → "Troubleshooting" |
| "Model not found" | `README.md` → "Troubleshooting" |
| UnicodeEncodeError | Fixed in latest code |
| "No reports matched" | Check glob pattern in `train_qoe_model.py` usage |

---

## 📊 System Capabilities at a Glance

| Feature | Status | Details |
|---------|--------|---------|
| Video Processing | ✅ Working | `process_video.py` |
| FFmpeg Detection | ✅ Working | Freeze, black, silence |
| Feature Extraction | ✅ Working | 11 features per 10s window |
| ML Training | ✅ Working | Isolation Forest |
| ML Scoring | ✅ Working | Anomaly detection |
| Batch Processing | ✅ Working | Glob patterns supported |
| JSON Reports | ✅ Working | Structured output |
| Documentation | ✅ Complete | 4 comprehensive guides |
| Windows Support | ✅ Working | Tested on Windows 10+ |
| Linux/macOS Support | ✅ Expected | Not tested but compatible |

---

## 🎓 Learning Path

### Beginner (0-30 minutes)
1. Read `QUICK_START.md` (10 min)
2. Install dependencies (5 min)
3. Process test video (5 min)
4. Review generated report (10 min)

**Outcome**: Understand basic workflow

### Intermediate (30-60 minutes)
1. Process 5+ videos (20 min)
2. Train a model (5 min)
3. Score test videos (5 min)
4. Read `DEMO_RESULTS.md` (30 min)

**Outcome**: Can use the system independently

### Advanced (1-2 hours)
1. Read `README.md` completely (45 min)
2. Review `qoe_ai.py` code (30 min)
3. Customize detection thresholds (15 min)
4. Read `PROJECT_SUMMARY.md` (30 min)

**Outcome**: Understand architecture and can extend

### Expert (2+ hours)
1. Review all Python source code (60 min)
2. Modify feature extraction (30 min)
3. Add custom detectors (60 min)
4. Integrate with your pipeline (varies)

**Outcome**: Can customize and extend the system

---

## 🔗 Quick Command Reference

```bash
# Setup
pip install -r requirements.txt
ffmpeg -version  # Verify FFmpeg

# Process video
python process_video.py video.ts -v

# Train model
python train_qoe_model.py --reports-glob "good_videos/*_report.json" -v

# Score video
python score_report.py report.json --model qoe_model.joblib -v

# Batch score
python score_report.py "test/**/*_report.json" --model qoe_model.joblib -v

# Custom window size
python process_video.py video.ts --window-size 5.0 --hop-size 5.0 -v

# Help
python process_video.py --help
python train_qoe_model.py --help
python score_report.py --help
```

---

## 📞 Support Resources

| Need | Resource |
|------|----------|
| Quick help | `QUICK_START.md` |
| Detailed info | `README.md` |
| Examples | `DEMO_RESULTS.md` |
| Overview | `PROJECT_SUMMARY.md` |
| FFmpeg docs | https://ffmpeg.org/documentation.html |
| Isolation Forest | https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html |
| Python help | https://docs.python.org/3/ |

---

## 🎯 Next Steps

**Choose your path:**

- 🏃 **Quick Start**: Go to `QUICK_START.md` and start processing videos now
- 📖 **Learn First**: Read `README.md` for complete understanding
- 🧪 **See Example**: Check `DEMO_RESULTS.md` for real test case
- 📊 **Executive Summary**: Read `PROJECT_SUMMARY.md` for overview
- 💻 **Code Deep Dive**: Open `qoe_ai.py` and `video_detector.py`

---

## ✅ Success Checklist

Before proceeding, verify:

- [ ] Python 3.8+ installed: `python --version`
- [ ] FFmpeg installed: `ffmpeg -version`
- [ ] Dependencies installed: `pip install -r requirements.txt`
- [ ] Can process test video: `python process_video.py TS/test.ts -v`
- [ ] Report generated: Check for `TS/test_report.json`
- [ ] Understand workflow: Read `QUICK_START.md`

**All checked?** → You're ready to analyse your videos! 🚀

---

## 📈 Project Statistics

```
Created:        February 10, 2026
Language:       Python 3.8+
Code Lines:     ~1,180
Documentation:  ~40 KB (5 files)
Dependencies:   numpy, scikit-learn, joblib
Test Status:    ✅ Validated
System Status:  ✅ Production Ready
```

---

**Current Location**: You are here → `INDEX.md`  
**Recommended Next**: `QUICK_START.md` → Start using the system in 5 minutes

---

_Navigation: [Quick Start](QUICK_START.md) | [README](README.md) | [Demo Results](DEMO_RESULTS.md) | [Project Summary](PROJECT_SUMMARY.md)_
