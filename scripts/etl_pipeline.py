"""Run the existing Bluestock cleaning and database scripts in order.
Run from project root: python scripts/etl_pipeline.py
"""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]

def find_script(name):
    for folder in (ROOT, ROOT / "scripts"):
        path = folder / name
        if path.is_file():
            return path
    return None

def run(path):
    print(f"\n--- Running {path.relative_to(ROOT)} ---")
    subprocess.run([sys.executable, str(path)], cwd=ROOT, check=True)

def main():
    cleaners = [
        "clean_nav_history.py",
        "clean_investor_transactions.py",
        "clean_scheme_performance.py",
        "clean_remaining_datasets.py",
    ]
    for name in cleaners:
        path = find_script(name)
        if path:
            run(path)
        else:
            print(f"WARNING: {name} not found; skipped")

    db_loader = find_script("load_database.py")
    if not db_loader:
        raise FileNotFoundError("load_database.py not found in project root or scripts/")
    run(db_loader)

    for name in ("check_amfi_codes.py", "run_queries.py"):
        path = find_script(name)
        if path:
            run(path)
        else:
            print(f"Optional script {name} not found; skipped")
    print("\nPipeline completed. Review validation messages and row counts.")

if __name__ == "__main__":
    try:
        main()
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        print(f"PIPELINE FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1)
