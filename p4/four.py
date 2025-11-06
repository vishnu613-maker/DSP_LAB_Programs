import re
import os

# Patterns for bad practices and vulnerabilities (language-agnostic)
VULN_PATTERNS = [
    (re.compile(r'password\s*=\s*["\'].*["\']', re.IGNORECASE), "Hardcoded password"),
    (re.compile(r'(api[_-]key|token)\s*=\s*["\'].*["\']', re.IGNORECASE), "Hardcoded secret/API key"),
    (re.compile(r'eval\s*\(', re.IGNORECASE), "Use of eval() - dangerous function"),
    (re.compile(r'exec\s*\(', re.IGNORECASE), "Use of exec() - dangerous function"),
    (re.compile(r'system\s*\(', re.IGNORECASE), "Use of system() - possible command injection"),
    (re.compile(r'SELECT\s+.*\s+FROM.*\+.*', re.IGNORECASE), "Possible SQL injection (string concatenation in SELECT)"),
    (re.compile(r'md5\s*\(', re.IGNORECASE), "Use of weak hash function (md5)"),
    (re.compile(r'sha1\s*\(', re.IGNORECASE), "Use of weak hash function (sha1)"),
    (re.compile(r'pickle\.load', re.IGNORECASE), "Use of pickle.load - unsafe deserialization"),
    (re.compile(r'os\.chmod\(.*0777.*\)', re.IGNORECASE), "Setting world-writable permissions"),
    (re.compile(r'<script>', re.IGNORECASE), "Hardcoded HTML <script> block (possible XSS)")
]

def scan_file(filepath):
    findings = []
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        for pattern, desc in VULN_PATTERNS:
            for match in pattern.finditer(content):
                findings.append({
                    "pattern": desc,
                    "match": match.group(),
                    "line": content[:match.start()].count('\n') + 1
                })
    except Exception as ex:
        findings.append({"pattern": "ERROR", "match": str(ex), "line": "N/A"})
    return findings

def scan_specific_files(directory, filenames):
    results = {}
    for file in filenames:
        path = os.path.join(directory, file)
        if os.path.isfile(path):
            result = scan_file(path)
            if result:
                results[path] = result
    return results

if __name__ == "__main__":
    import sys
    target_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    files_to_scan = ["good_code.py"]  
    results = scan_specific_files(target_dir, files_to_scan)
    for filename, issues in results.items():
        print(f"\n[RESULTS] {filename}:")
        for finding in issues:
            print(f" - Line {finding['line']}: {finding['pattern']} => {finding['match']}")
    if not results:
        print("No issues found.")
