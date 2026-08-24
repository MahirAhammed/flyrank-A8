import json
import sys
from pathlib import Path
from app.report import get_report_data

if __name__ == "__main__":
    data = get_report_data()
    print(json.dumps(data, indent=2))