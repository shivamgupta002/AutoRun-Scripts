# Script Runner with Logging and Retry Mechanism

A robust Python tool that runs all scripts in a folder, captures their output, handles failures, and generates comprehensive logs and reports.

## Features

✅ **Automatic Script Discovery** - Finds all `.py` files in your scripts folder
✅ **Dual-Pass Execution** - Runs all scripts first, then retries failed ones
✅ **Terminal Output Capture** - Captures both stdout and stderr for each script
✅ **Individual Logs** - Saves separate log files for each script
✅ **Retry Mechanism** - Automatically retries failed scripts with separate retry logs
✅ **Comprehensive Reports** - Generates both text and JSON summary reports
✅ **Success Rate Tracking** - Shows detailed statistics on pass/fail/retry counts
✅ **Timestamp Organization** - Logs organized by execution date/time

## Installation

No external dependencies required! Uses only Python standard library.

```bash
# Just copy script_runner.py to your project
cp script_runner.py /path/to/your/project/
```

## Usage

### Basic Usage

```bash
python script_runner.py <script_folder>
```

**Example:**
```bash
python script_runner.py ./my_scripts
```

This creates a `logs/` folder in the current directory.

### With Custom Log Directory

```bash
python script_runner.py <script_folder> <log_folder>
```

**Example:**
```bash
python script_runner.py ./my_scripts ./custom_logs
```

## How It Works

### Phase 1: Initial Execution
1. Discovers all `*.py` files in the script folder
2. Runs each script sequentially
3. Captures stdout and stderr
4. Tracks which scripts passed/failed

### Phase 2: Retry Execution
1. Only runs scripts that failed in Phase 1
2. Saves retry logs separately
3. Updates final status for each script

### Phase 3: Report Generation
1. Generates comprehensive text report
2. Generates JSON report for programmatic use
3. Shows success rate and summary statistics

## Output Structure

```
logs/
└── run_20240115_143522/          # Timestamped run folder
    ├── FINAL_REPORT.txt           # Text summary
    ├── FINAL_REPORT.json          # JSON data
    ├── script1.py.log             # Script 1 initial run log
    ├── script2.py.log             # Script 2 initial run log
    ├── script2.py.retry.log       # Script 2 retry log (only if failed)
    └── script3.py.log             # Script 3 initial run log
```

## Output Files Explained

### FINAL_REPORT.txt
Human-readable summary containing:
- Execution timestamps
- Total scripts count
- Pass/fail counts for first run
- Retry statistics
- Final pass/fail counts
- Individual script results
- Overall success rate

Example:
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

Success Rate: 100.0%
```

### FINAL_REPORT.json
Machine-readable format with complete execution data:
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
      "name": "script1.py",
      "path": "/path/to/script1.py",
      "first_run": "PASSED",
      "retried": false,
      "final_status": null
    }
  ]
}
```

### Individual Script Logs (`.log` files)
Each script gets its own log file containing:
- Script name and timestamp
- All stdout output
- All stderr output

### Retry Logs (`.retry.log` files)
Only created for scripts that failed and were retried, containing:
- Retry timestamp
- Retry output
- Final exit status

## Example Scenario

Suppose you have 3 scripts:

1. **script1.py** - Processes data ✅
2. **script2.py** - API integration (fails due to network issue) ❌
3. **script3.py** - Generates report ✅

### Execution Flow:

```
Phase 1: Initial Run
  script1.py  ✅ PASSED
  script2.py  ❌ FAILED
  script3.py  ✅ PASSED

Phase 2: Retry Failed Scripts
  script2.py  ✅ PASSED (retry successful!)

Phase 3: Report Generated
  Total Scripts: 3
  Final Status - Passed: 3 ✅
  Success Rate: 100.0%
```

## Error Handling

### Script Timeouts
Scripts that run longer than 10 minutes will be terminated with a timeout error.
- Change timeout in code: `timeout=600` (line ~95)

### Missing Script Folder
If the provided path doesn't exist, the runner will exit with an error message.

### No Scripts Found
If no `.py` files are found, the runner will notify you and create an empty report.

### Script Errors
- Both stdout and stderr are captured and logged
- Non-zero exit codes mark scripts as failed
- Exceptions during script execution are caught and logged

## Exit Codes

- `0` - Successful execution (all scripts passed or retried successfully)
- `1` - Invalid arguments or missing script folder
- Scripts' own exit codes are captured but don't affect the runner's exit code

## Advanced Usage

### Programmatic Usage

```python
from script_runner import ScriptRunner

# Create runner instance
runner = ScriptRunner("./my_scripts", "./logs")

# Run all scripts
runner.run_all_scripts()

# Access results programmatically
print(runner.results)
```

### Analyzing Results

```python
import json

with open("logs/run_*/FINAL_REPORT.json") as f:
    data = json.load(f)
    
print(f"Success Rate: {data['summary']['final_passed']}/{data['summary']['total']}")
```

## Tips & Best Practices

1. **Organize Scripts** - Keep scripts in a dedicated folder with meaningful names
2. **Exit Codes** - Ensure scripts exit with code 0 on success, non-zero on failure
3. **Output** - Use print() for informational messages (captured in logs)
4. **Dependencies** - Ensure all script dependencies are installed before running
5. **Permissions** - Make sure the runner has read access to the scripts folder
6. **Large Outputs** - Very large stdout/stderr will be captured but may be slow

## Testing

Test the runner with sample scripts:

```bash
# Sample scripts are provided in sample_scripts/ folder
python script_runner.py ./sample_scripts

# View the generated report
cat logs/run_*/FINAL_REPORT.txt
```

## Troubleshooting

### Q: Logs folder is empty or missing
A: Ensure you have write permissions in the current directory. The runner creates `logs/` automatically.

### Q: Scripts aren't being discovered
A: Make sure:
- Scripts end with `.py` extension
- Scripts don't start with underscore `_`
- You're providing the correct path

### Q: Script failed but retry succeeded - how do I know?
A: Check:
- The script's `.retry.log` file
- The `FINAL_REPORT.json` - `retried` field shows True
- The `FINAL_REPORT.txt` - Lists final status separately

### Q: How do I change the log directory location?
A: Pass it as the second argument:
```bash
python script_runner.py ./scripts /var/logs/my_project
```

## License

MIT - Use freely in your projects!

## Support

For issues or questions, check:
1. The generated logs in `logs/run_*/`
2. The `FINAL_REPORT.txt` for overall summary
3. Individual script `.log` files for detailed output
