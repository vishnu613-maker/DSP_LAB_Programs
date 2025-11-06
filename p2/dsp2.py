import hashlib
import itertools
import string
import time
import csv
import tkinter as tk
from tkinter import filedialog, messagebox
from tqdm import tqdm

# ---- Password Strength Checker ----
def check_strength(password):
    length = len(password)
    has_upper = any(c.isupper() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_symbol = any(c in string.punctuation for c in password)

    if length < 4:
        return "Weak"
    elif length >= 8 and has_upper and has_digit and has_symbol:
        return "Strong"
    elif length >= 4 and (has_upper or has_digit or has_symbol):
        return "Medium"
    else:
        return "Weak"

# ---- Hash Generator ----
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ---- Dictionary Attack ----
def dictionary_attack(target_hash, wordlist):
    for word in tqdm(wordlist, desc="Dictionary Attack Progress"):
        if hash_password(word) == target_hash:
            return word
    return None

# ---- Brute Force Attack ----
def brute_force_attack(target_hash, max_length=4):
    chars = string.ascii_lowercase + string.digits
    for length in range(1, max_length+1):
        for guess in tqdm(itertools.product(chars, repeat=length),
                          desc=f"Brute Force Length {length}"):
            password = ''.join(guess)
            if hash_password(password) == target_hash:
                return password
    return None

# ---- Export Results ----
def export_results(results, filename="password_report.csv"):
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Password", "Strength"])
        writer.writerows(results)
    print(f"[+] Results exported to {filename}")

# ---- GUI ----
def run_gui():
    def analyze_password():
        pwd = entry.get()
        hsh = hash_password(pwd)
        strength = check_strength(pwd)
        messagebox.showinfo("Analysis", f"Password: {pwd}\nHash: {hsh}\nStrength: {strength}")

    root = tk.Tk()
    root.title("Password Security Lab")

    tk.Label(root, text="Enter Password:").pack()
    entry = tk.Entry(root, show="*")
    entry.pack()

    tk.Button(root, text="Analyze", command=analyze_password).pack()
    root.mainloop()

if __name__ == "__main__":
    # Example run
    password = "abc1"
    hashed = hash_password(password)

    print("[*] Dictionary Attack Test")
    wordlist = ["password", "1234", "abc1", "qwerty"]
    found = dictionary_attack(hashed, wordlist)
    print("Found:", found)

    print("[*] Brute Force Test")
    found = brute_force_attack(hashed, max_length=4)
    print("Found:", found)

    print("[*] Password Strength Checker")
    results = [(pwd, check_strength(pwd)) for pwd in ["123", "abcD", "Abc123!", "SuperStrongPass#2025"]]
    for r in results:
        print(r)

    export_results(results)

    # Launch GUI
    run_gui()
