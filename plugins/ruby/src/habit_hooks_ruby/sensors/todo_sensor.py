"""Pure-Python warning comment detector for Ruby files.

Replaces the grep+jq pipeline to drop the jq dependency and work on Windows
without a POSIX shell. Reads Ruby files and matches TODO, FIXME, and HACK
comments.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

# Match common warning comments, capturing the message
WARNING_PATTERN = re.compile(r"^\s*#+\s*(TODO|FIXME|HACK)[\s:]*(.*)$", re.IGNORECASE)

def find_warnings(files: list[str]) -> list[dict]:
    issues = []
    
    for filepath in files:
        try:
            path = Path(filepath)
            if not path.is_file():
                continue
                
            text = path.read_text(encoding="utf-8", errors="replace")
            for i, line in enumerate(text.splitlines(), start=1):
                match = WARNING_PATTERN.match(line)
                if match:
                    marker = match.group(1).upper()
                    message = match.group(2).strip()
                    full_message = f"{marker}: {message}" if message else marker
                    
                    issues.append({
                        "key": filepath,
                        "details": {
                            "file": filepath,
                            "line": i,
                            "message": full_message
                        }
                    })
        except Exception:
            # Ignore unreadable files (e.g. binary, permission denied)
            pass
            
    return issues


def main() -> int:
    files = sys.argv[1:]
    if not files:
        print("[]")
        return 0
        
    issues = find_warnings(files)
    
    if not issues:
        print("[]")
        return 0
        
    print(json.dumps([{
        "smell": "warning-comment",
        "details": {},
        "issues": issues
    }]))
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
