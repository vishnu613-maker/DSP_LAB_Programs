password = "123456"  # Hardcoded password!

def run_cmd(cmd):
    eval(cmd)  # Dangerous use of eval()

def query_db(user_input):
    query = "SELECT * FROM users WHERE username = '" + user_input + "'"
    # Possible SQL injection due to string concatenation
    print(query)

import hashlib
hash = hashlib.md5(b"secret")  # Use of weak md5 hash

import pickle
data = pickle.load(open("data.pkl", "rb"))  # Unsafe deserialization

import os
os.chmod("file.txt", 0o777)  # World-writable permission setting

html = "<script>alert('xss')</script>"  # Potential XSS
