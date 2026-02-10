# Code Style Guide

## Overview

This project follows professional Python coding standards with an emphasis on clear, maintainable code that reads naturally.

## Comment Philosophy

### DO: Write comments that explain WHY

```python
# Good: Explains reasoning
# The model's decision_function returns higher scores for normal patterns,
# so we invert it to get anomaly scores
anomaly_score = -normal_score
```

### DON'T: Write comments that repeat the code

```python
# Bad: States the obvious
# Multiply normal_score by -1
anomaly_score = -normal_score
```

## Docstring Standards

### Module-Level Docstrings

```python
"""
Brief one-line description.

Longer explanation of what this module does, why it exists,
and how it fits into the larger system.
"""
```

### Function Docstrings

```python
def process_data(input_file: str, threshold: float = 0.5) -> Dict[str, Any]:
    """
    Brief description of what the function does.
    
    Longer explanation providing context about when to use this function,
    what approach it takes, and any important details.
    
    Args:
        input_file: What this parameter is and what format it should be
        threshold: What this controls and typical values
        
    Returns:
        Description of return value and its structure
    """
```

## Code Structure

### 1. Imports

Group imports logically:
```python
# Standard library
import json
import sys
from pathlib import Path

# Third-party
import numpy as np
from sklearn.ensemble import IsolationForest

# Local modules
from video_detector import run_ffmpeg_detector
from qoe_ai import events_to_windows
```

### 2. Constants

Define constants at module level with clear names:
```python
# Quality grade thresholds
EXCELLENT_THRESHOLD = 90
GOOD_THRESHOLD = 75
FAIR_THRESHOLD = 60
POOR_THRESHOLD = 40
```

### 3. Functions

Keep functions focused and well-named:
```python
def calculate_quality_score(events: List[Event], duration: float) -> float:
    """Calculate overall quality score from detected events."""
    # Implementation
```

## Variable Naming

### Clarity over Brevity

```python
# Good: Clear meaning
anomaly_percentage = (anomalies / total) * 100

# Acceptable for short scope
pct = (n / total) * 100

# Bad: Too cryptic
ap = (a / t) * 100
```

### Common Conventions

- `n_items` or `num_items` for counts
- `is_valid` or `has_feature` for booleans  
- `start_time`, `end_time` for temporal values
- `input_file`, `output_path` for file paths
- `X` for feature matrices (ML convention)
- `model` for ML model instances

## Comment Placement

### Before Complex Logic

```python
# Calculate percentage-based features
# These normalize for different window sizes
wlen = max(1e-6, w1 - w0)  # Avoid division by zero
freeze_pct = freeze_s / wlen
```

### Inline for Clarifications

```python
contamination=0.02,  # Expected percentage of outliers
random_state=42,     # For reproducible results
```

### Section Headers

```python
# Collect all feature vectors from the reports
X_all = []
feature_names = None
skipped = 0

for path in report_paths:
    # ... processing code
```

## Error Messages

### Be Specific and Helpful

```python
# Good: Tells user what to do
if not paths:
    print("Error: No report files matched: {pattern}", file=sys.stderr)
    print("Make sure you've processed videos first with process_video.py", file=sys.stderr)
    return 1

# Bad: Not actionable
if not paths:
    print("No files found")
    return 1
```

## Progress Messages

### Informative and Professional

```python
# Good: Clear progress indication
if verbose:
    print(f"Processing: {input_file}")
    print("Step 1/3: Getting video information...")
    print(f"  Duration: {duration:.2f}s")

# Bad: Too terse
if verbose:
    print("Processing...")
```

## Type Hints

Use type hints for function signatures:

```python
def score_windows(
    model: IsolationForest,
    X: np.ndarray
) -> Tuple[np.ndarray, np.ndarray]:
    """Score windows using trained model."""
```

## Code Organisation

### Logical Flow

1. Validate inputs
2. Load/prepare data
3. Process data
4. Generate outputs
5. Handle errors

```python
def process_video(input_file: str) -> Dict[str, Any]:
    """Process video and generate report."""
    
    # Validate input
    if not Path(input_file).exists():
        raise FileNotFoundError(f"Video not found: {input_file}")
    
    # Load metadata
    info = get_video_info(input_file)
    
    # Run analysis
    events = detect_quality_issues(input_file)
    
    # Generate report
    report = build_report(info, events)
    
    return report
```

## Constants vs Magic Numbers

### Replace Magic Numbers with Named Constants

```python
# Good: Named constant
FREEZE_SEVERITY_WEIGHT = 5
score -= freeze_pct * FREEZE_SEVERITY_WEIGHT

# Acceptable with inline comment
score -= freeze_pct * 5  # Video freezes are critical

# Bad: No context
score -= freeze_pct * 5
```

## Line Length

- Target: 88 characters (Black formatter default)
- Maximum: 100 characters
- Break long lines at logical points:

```python
# Good: Logical breaks
report = {
    "video_info": video_info,
    "quality_score": qoe_score,
    "summary": summary,
}

# Good: Function call with many args
model = train_isolation_forest(
    X_train=features,
    contamination=0.02,
    random_state=42,
)
```

## String Formatting

Use f-strings for readability:

```python
# Good: Clear and concise
print(f"Loaded {count} files from {directory}")

# Acceptable: For compatibility
print("Loaded {} files from {}".format(count, directory))

# Avoid: Harder to read
print("Loaded " + str(count) + " files from " + directory)
```

## File I/O

### Always Use Context Managers

```python
# Good: Automatic cleanup
with open(report_path, "r", encoding="utf-8") as f:
    data = json.load(f)

# Bad: Manual cleanup required
f = open(report_path, "r")
data = json.load(f)
f.close()
```

## Exception Handling

### Be Specific About What You Catch

```python
# Good: Specific exception
try:
    model = load_model(model_path)
except FileNotFoundError:
    print(f"Model not found: {model_path}", file=sys.stderr)
    return 1

# Bad: Too broad
try:
    model = load_model(model_path)
except Exception as e:
    print(f"Error: {e}")
    return 1
```

## Command-Line Arguments

### Provide Clear Help Text

```python
parser.add_argument(
    "--contamination",
    type=float,
    default=0.02,
    help="Expected percentage of outliers in training data, typically 0.01-0.05 (default: 0.02)"
)
```

## Testing Comments

### Document Test Purpose

```python
# Test that the model correctly identifies clean videos
def test_clean_video_scoring():
    """Verify that videos with no issues get high scores."""
    # Setup
    # Execute  
    # Assert
```

## Examples to Follow

### Good Function Structure

```python
def analyze_video(
    input_file: str,
    options: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Analyse video file for quality issues.
    
    Runs FFmpeg detectors and generates a comprehensive quality report
    including both heuristic scores and ML-ready features.
    
    Args:
        input_file: Path to video file (TS, MP4, etc.)
        options: Configuration options for analysis
        
    Returns:
        Quality report with metadata, events, and features
    """
    # Validate inputs
    if not Path(input_file).exists():
        raise FileNotFoundError(f"Video not found: {input_file}")
    
    # Extract metadata
    video_info = get_video_info(input_file)
    duration = video_info.get("duration", 0.0)
    
    # Run quality detectors
    events = run_detectors(input_file, options)
    
    # Build feature matrix for ML
    features = extract_features(events, duration)
    
    # Compile report
    return {
        "video_info": video_info,
        "events": events,
        "features": features,
    }
```

## Summary

- **Comments explain WHY, not WHAT**
- **Docstrings provide context and usage**
- **Variable names are clear and descriptive**
- **Error messages are helpful and actionable**
- **Code is organized logically**
- **Type hints improve clarity**
- **Professional tone throughout**

This style guide ensures the codebase remains maintainable, readable, and professional.
