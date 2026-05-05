#!/usr/bin/env python3
"""
Script Runner with Logging and Retry Mechanism
Runs all Python scripts in a folder, captures output, and generates reports
"""

import os
import sys
import subprocess
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Tuple
import time

class ScriptRunner:
    def __init__(self, script_folder: str, log_folder: str = None):
        """
        Initialize the ScriptRunner
        
        Args:
            script_folder: Path to folder containing Python scripts
            log_folder: Path to store logs (default: logs/ in current directory)
        """
        self.script_folder = Path(script_folder)
        self.log_folder = Path(log_folder or "logs")
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.run_folder = self.log_folder / f"run_{self.timestamp}"
        
        # Create log folders
        self.run_folder.mkdir(parents=True, exist_ok=True)
        
        # Track results
        self.results = {
            "start_time": datetime.now().isoformat(),
            "scripts": [],
            "summary": {
                "total": 0,
                "passed": 0,
                "failed": 0,
                "retried": 0,
                "final_passed": 0
            }
        }
        
    def discover_scripts(self) -> List[Path]:
        """Discover all Python scripts in the folder"""
        if not self.script_folder.exists():
            raise FileNotFoundError(f"Script folder not found: {self.script_folder}")
        
        scripts = sorted(self.script_folder.glob("*.py"))
        # Exclude common utility files
        scripts = [s for s in scripts if not s.name.startswith("_")]
        
        if not scripts:
            print(f"⚠️  No Python scripts found in {self.script_folder}")
            return []
        
        print(f"✅ Found {len(scripts)} script(s) to run\n")
        return scripts
    
    def run_script(self, script_path: Path, retry: bool = False) -> Tuple[bool, str, str]:
        """
        Run a single script and capture output
        
        Returns:
            Tuple of (success: bool, stdout: str, stderr: str)
        """
        script_name = script_path.name
        retry_text = " (RETRY)" if retry else ""
        
        print(f"{'='*70}")
        print(f"Running: {script_name}{retry_text}")
        print(f"{'='*70}")
        
        try:
            result = subprocess.run(
                [sys.executable, str(script_path)],
                capture_output=True,
                text=True,
                timeout=600  # 10 minute timeout per script
            )
            
            stdout = result.stdout
            stderr = result.stderr
            success = result.returncode == 0
            
            # Print output to terminal
            if stdout:
                print(stdout)
            if stderr:
                print(f"[STDERR]\n{stderr}", file=sys.stderr)
            
            status = "✅ PASSED" if success else "❌ FAILED"
            print(f"\n{status}: {script_name}{retry_text}\n")
            
            return success, stdout, stderr
            
        except subprocess.TimeoutExpired:
            error_msg = f"⏱️  Script timeout (exceeded 600 seconds)"
            print(f"❌ FAILED: {script_name}{retry_text} - {error_msg}\n")
            return False, "", error_msg
        except Exception as e:
            error_msg = f"Error running script: {str(e)}"
            print(f"❌ FAILED: {script_name}{retry_text} - {error_msg}\n")
            return False, "", error_msg
    
    def save_script_log(self, script_name: str, stdout: str, stderr: str):
        """Save individual script log to file"""
        log_file = self.run_folder / f"{script_name}.log"
        
        with open(log_file, "w") as f:
            f.write(f"Script: {script_name}\n")
            f.write(f"Timestamp: {datetime.now().isoformat()}\n")
            f.write("="*70 + "\n\n")
            
            if stdout:
                f.write("[STDOUT]\n")
                f.write(stdout)
                f.write("\n\n")
            
            if stderr:
                f.write("[STDERR]\n")
                f.write(stderr)
                f.write("\n\n")
        
        print(f"📝 Log saved: {log_file}")
    
    def run_all_scripts(self):
        """Run all scripts and handle retries"""
        scripts = self.discover_scripts()
        
        if not scripts:
            self.generate_report()
            return
        
        failed_scripts = []
        
        # First pass: Run all scripts
        print(f"\n{'#'*70}")
        print("FIRST PASS: Running all scripts")
        print(f"{'#'*70}\n")
        
        for script_path in scripts:
            script_name = script_path.name
            success, stdout, stderr = self.run_script(script_path)
            
            # Save individual log
            self.save_script_log(script_name, stdout, stderr)
            
            # Track result
            self.results["scripts"].append({
                "name": script_name,
                "path": str(script_path),
                "first_run": "PASSED" if success else "FAILED",
                "retried": False,
                "final_status": None
            })
            
            self.results["summary"]["total"] += 1
            
            if success:
                self.results["summary"]["passed"] += 1
            else:
                self.results["summary"]["failed"] += 1
                failed_scripts.append(script_path)
        
        # Second pass: Retry failed scripts
        if failed_scripts:
            print(f"\n{'#'*70}")
            print(f"SECOND PASS: Retrying {len(failed_scripts)} failed script(s)")
            print(f"{'#'*70}\n")
            
            for script_path in failed_scripts:
                script_name = script_path.name
                success, stdout, stderr = self.run_script(script_path, retry=True)
                
                # Save retry log
                retry_log_file = self.run_folder / f"{script_name}.retry.log"
                with open(retry_log_file, "w") as f:
                    f.write(f"Script: {script_name} (RETRY)\n")
                    f.write(f"Timestamp: {datetime.now().isoformat()}\n")
                    f.write("="*70 + "\n\n")
                    if stdout:
                        f.write("[STDOUT]\n" + stdout + "\n\n")
                    if stderr:
                        f.write("[STDERR]\n" + stderr + "\n\n")
                
                # Update result
                for script_record in self.results["scripts"]:
                    if script_record["name"] == script_name:
                        script_record["retried"] = True
                        script_record["final_status"] = "PASSED" if success else "FAILED"
                        
                        self.results["summary"]["retried"] += 1
                        if success:
                            self.results["summary"]["final_passed"] += 1
                            self.results["summary"]["failed"] -= 1
                        break
                
                print(f"📝 Retry log saved: {retry_log_file}")
            
            # Update final passed count for first-run successes
            self.results["summary"]["final_passed"] += self.results["summary"]["passed"]
        else:
            # No retries needed
            self.results["summary"]["final_passed"] = self.results["summary"]["passed"]
        
        # Generate final report
        self.generate_report()
    
    def generate_report(self):
        """Generate comprehensive final report"""
        self.results["end_time"] = datetime.now().isoformat()
        
        # Create text report
        report_file = self.run_folder / "FINAL_REPORT.txt"
        json_file = self.run_folder / "FINAL_REPORT.json"
        
        summary = self.results["summary"]
        
        report_text = f"""
{'='*70}
SCRIPT EXECUTION FINAL REPORT
{'='*70}

Execution Time: {self.results['start_time']} to {self.results['end_time']}
Log Directory: {self.run_folder}

{'='*70}
SUMMARY
{'='*70}

Total Scripts:           {summary['total']}
First Run - Passed:     {summary['passed']}
First Run - Failed:     {summary['failed']}
Retried Scripts:        {summary['retried']}
Final Status - Passed:  {summary['final_passed']}
Final Status - Failed:  {summary['total'] - summary['final_passed']}

{'='*70}
DETAILED RESULTS
{'='*70}

"""
        
        # Add detailed results
        for i, script in enumerate(self.results["scripts"], 1):
            report_text += f"\n{i}. {script['name']}\n"
            report_text += f"   Path: {script['path']}\n"
            report_text += f"   First Run: {script['first_run']}\n"
            
            if script['retried']:
                report_text += f"   Retried: Yes\n"
                report_text += f"   Final Status: {script['final_status']}\n"
            
            status_symbol = "✅" if (script['final_status'] == "PASSED" or 
                                    (script['final_status'] is None and script['first_run'] == "PASSED")) else "❌"
            report_text += f"   {status_symbol}\n"
        
        report_text += f"\n{'='*70}\n"
        
        # Calculate success percentage
        if summary['total'] > 0:
            success_rate = (summary['final_passed'] / summary['total']) * 100
            report_text += f"Success Rate: {success_rate:.1f}%\n"
        
        report_text += f"{'='*70}\n"
        
        # Save reports
        with open(report_file, "w") as f:
            f.write(report_text)
        
        with open(json_file, "w") as f:
            json.dump(self.results, f, indent=2)
        
        # Print to terminal
        print("\n" + "="*70)
        print(report_text)
        print("="*70)
        
        print(f"\n📊 Full report saved to:")
        print(f"   Text: {report_file}")
        print(f"   JSON: {json_file}")
        print(f"   Logs: {self.run_folder}")
        print(f"\n✅ Script execution complete!")


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: python script_runner.py <script_folder> [log_folder]")
        print("\nExample:")
        print("  python script_runner.py ./my_scripts")
        print("  python script_runner.py ./my_scripts ./my_logs")
        sys.exit(1)
    
    script_folder = sys.argv[1]
    log_folder = sys.argv[2] if len(sys.argv) > 2 else "logs"
    
    runner = ScriptRunner(script_folder, log_folder)
    runner.run_all_scripts()


if __name__ == "__main__":
    main()
