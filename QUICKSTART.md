# Quick Start Guide

## 1️⃣ Basic Setup (2 minutes)

```bash
# Copy script_runner.py to your project
cp script_runner.py /path/to/your/project/

# Navigate to your project
cd /path/to/your/project/
```

## 2️⃣ Run Your Scripts

```bash
# Option A: Scripts in ./my_scripts folder
python script_runner.py ./my_scripts

# Option B: Scripts in a custom location with custom log folder
python script_runner.py /absolute/path/to/scripts ./custom_logs
```

## 3️⃣ Check Results

```bash
# View the final report
cat logs/run_*/FINAL_REPORT.txt

# View individual script logs
ls -la logs/run_*/

# View JSON report for programmatic access
cat logs/run_*/FINAL_REPORT.json
```

---

## 📋 Complete Example

### Step 1: Create your scripts folder

```bash
mkdir my_scripts
```

### Step 2: Create some test scripts

**my_scripts/setup.py:**
```python
print("Setting up database...")
print("Database initialized")
```

**my_scripts/etl.py:**
```python
print("Running ETL pipeline...")
print("100 records processed")
print("ETL complete")
```

**my_scripts/validate.py:**
```python
print("Validating data...")
print("All validations passed")
```

### Step 3: Run the runner

```bash
python script_runner.py ./my_scripts
```

### Step 4: View results

```bash
# Terminal output will show:
# - Each script running
# - Real-time output
# - Pass/Fail status
# - Final report with success rate

# Detailed logs stored in:
# logs/run_20240115_143522/
#   ├── FINAL_REPORT.txt
#   ├── FINAL_REPORT.json
#   ├── setup.py.log
#   ├── etl.py.log
#   └── validate.py.log
```

---

## 🔄 Understanding the Flow

```
┌─────────────────────────────────────────────────┐
│ Phase 1: Initial Execution                      │
├─────────────────────────────────────────────────┤
│ ✅ script1.py - PASSED                          │
│ ❌ script2.py - FAILED                          │
│ ✅ script3.py - PASSED                          │
└─────────────────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────┐
│ Phase 2: Retry Failed Scripts                   │
├─────────────────────────────────────────────────┤
│ ✅ script2.py - PASSED (retry successful)       │
└─────────────────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────┐
│ Phase 3: Generate Reports                       │
├─────────────────────────────────────────────────┤
│ Total: 3 | Passed: 3 | Failed: 0                │
│ Success Rate: 100.0%                            │
│ Logs: logs/run_20240115_143522/                │
└─────────────────────────────────────────────────┘
```

---

## 📊 Report Examples

### FINAL_REPORT.txt Preview

```
======================================================================
SCRIPT EXECUTION FINAL REPORT
======================================================================

Execution Time: 2024-01-15T14:35:22.123456 to 2024-01-15T14:35:45.678901
Log Directory: logs/run_20240115_143522

======================================================================
SUMMARY
======================================================================

Total Scripts:           3
First Run - Passed:     2
First Run - Failed:     1
Retried Scripts:        1
Final Status - Passed:  3
Final Status - Failed:  0

======================================================================
DETAILED RESULTS
======================================================================

1. setup.py
   Path: /home/user/my_scripts/setup.py
   First Run: PASSED
   ✅

2. etl.py
   Path: /home/user/my_scripts/etl.py
   First Run: FAILED
   Retried: Yes
   Final Status: PASSED
   ✅

3. validate.py
   Path: /home/user/my_scripts/validate.py
   First Run: PASSED
   ✅

Success Rate: 100.0%
```

### FINAL_REPORT.json Preview

```json
{
  "start_time": "2024-01-15T14:35:22.123456",
  "end_time": "2024-01-15T14:35:45.678901",
  "summary": {
    "total": 3,
    "passed": 2,
    "failed": 1,
    "retried": 1,
    "final_passed": 3
  },
  "scripts": [
    {
      "name": "setup.py",
      "path": "/home/user/my_scripts/setup.py",
      "first_run": "PASSED",
      "retried": false,
      "final_status": null
    },
    {
      "name": "etl.py",
      "path": "/home/user/my_scripts/etl.py",
      "first_run": "FAILED",
      "retried": true,
      "final_status": "PASSED"
    }
  ]
}
```

---

## 🎯 Key Features at a Glance

| Feature | Benefit |
|---------|---------|
| **Auto Discovery** | No need to list scripts manually |
| **Dual-Pass** | Runs all scripts, then retries failures |
| **Terminal Capture** | Sees real-time output AND saves to logs |
| **Individual Logs** | Debug specific scripts easily |
| **Retry Logs** | Know why retries succeeded/failed |
| **Reports** | Text AND JSON formats available |
| **Statistics** | Success rate and detailed counts |
| **Timestamps** | Multiple runs organized by date/time |

---

## ⚙️ Customization

### Change Timeout (per script)

Edit `script_runner.py`, find this line (~95):
```python
timeout=600  # 10 minutes
```

Change to your desired seconds, e.g.:
```python
timeout=1800  # 30 minutes
```

### Exclude Certain Scripts

Scripts starting with `_` are automatically excluded.
Rename scripts to exclude: `_old_script.py`

### Custom Log Format

Edit the `save_script_log()` method to customize log file format.

---

## 🐛 Troubleshooting

### Scripts not found?
```bash
# Check if files exist and have .py extension
ls -la your_scripts_folder/
```

### Permission denied?
```bash
# Make runner executable
chmod +x script_runner.py
```

### Want to debug a single script?
```bash
# Check its individual log file
cat logs/run_*/script_name.py.log
```

### Need to re-run with different settings?
Each run creates a new timestamped folder, so you can safely run multiple times!

---

## 📞 Common Questions

**Q: Do scripts need to be in a specific format?**
A: No! Any regular Python script works. Just ensure they:
- Use `exit(0)` for success or `exit(1)` for failure
- Don't require interactive input

**Q: Can I run scripts in parallel?**
A: Currently they run sequentially. For parallel execution, modify the `run_script()` calls using `threading` or `multiprocessing`.

**Q: How large can the output be?**
A: Limited only by your disk space. Very large outputs might be slow but will be captured.

**Q: What if a script hangs?**
A: It will timeout after 10 minutes (configurable). The runner will move on to the next script.

---

## 🚀 Next Steps

1. ✅ Copy `script_runner.py` to your project
2. ✅ Test with sample scripts (provided)
3. ✅ Add your own scripts to a folder
4. ✅ Run and check logs
5. ✅ Customize as needed

Happy scripting! 🎉
