import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import pandas as pd
import re
from collections import Counter

# -----------------------------
# Utility Functions
# -----------------------------

def equivalence_class_stats(df, quasi_identifiers):
    keys = df[quasi_identifiers].apply(lambda row: tuple(row), axis=1)
    counts = Counter(keys)
    eq_sizes = [counts[k] for k in keys]
    df["eq_size"] = eq_sizes
    min_k = df["eq_size"].min()
    unique_fraction = (df["eq_size"] == 1).mean()
    return {
        "min_k": int(min_k),
        "unique_fraction": float(unique_fraction),
        "eq_size_distribution": dict(Counter(eq_sizes))
    }

def generalize_age(age, level):
    if level == 0:
        return age
    if level == 1:
        low = (age // 5) * 5
        return f"{low}-{low+4}"
    if level >= 2:
        low = (age // 10) * 10
        return f"{low}-{low+9}"

def generalize_zip(zipcode, level):
    zipcode = str(zipcode)
    if level == 0:
        return zipcode
    if level == 1:
        return zipcode[:4] + "*"
    return zipcode[:3] + ""

def anonymize_k(df, quasi_identifiers, k=3):
    df = df.copy()
    age_level, zip_level = 0, 0
    for _ in range(4):
        if "Age" in df.columns:
            df["Age_gen"] = df["Age"].apply(lambda a: generalize_age(int(a), age_level))
        if "Zipcode" in df.columns:
            df["Zip_gen"] = df["Zipcode"].apply(lambda z: generalize_zip(z, zip_level))
        qis = []
        for qi in quasi_identifiers:
            if qi == "Age":
                qis.append("Age_gen")
            elif qi == "Zipcode":
                qis.append("Zip_gen")
            else:
                qis.append(qi)
        stats = equivalence_class_stats(df, qis)
        if stats["min_k"] >= k:
            return df, stats
        if age_level < 2:
            age_level += 1
        elif zip_level < 2:
            zip_level += 1
    return df, stats

# -----------------------------
# UI Logic
# -----------------------------

def load_file():
    file_path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
    if not file_path:
        return
    try:
        df = pd.read_csv(file_path)
        data_display.delete(1.0, tk.END)
        data_display.insert(tk.END, f"Loaded Dataset ({len(df)} rows)\n\n")
        data_display.insert(tk.END, f"{df.head().to_string(index=False)}\n")

        # Compute risk before anonymization
        qis = ["Age", "Gender", "Zipcode"]
        before_stats = equivalence_class_stats(df, qis)
        data_display.insert(tk.END, "\n--- BEFORE ANONYMIZATION ---\n")
        data_display.insert(tk.END, f"Minimum k: {before_stats['min_k']}\n")
        data_display.insert(tk.END, f"Unique record fraction: {before_stats['unique_fraction']:.2%}\n")

        # Apply k-anonymity
        anon_df, after_stats = anonymize_k(df, qis, k=3)
        data_display.insert(tk.END, "\n--- AFTER ANONYMIZATION (k=3) ---\n")
        data_display.insert(tk.END, f"Minimum k: {after_stats['min_k']}\n")
        data_display.insert(tk.END, f"Unique record fraction: {after_stats['unique_fraction']:.2%}\n")

        data_display.insert(tk.END, "\nSample Anonymized Data:\n")
        cols = ["Age_gen" if "Age_gen" in anon_df else "Age",
                "Zip_gen" if "Zip_gen" in anon_df else "Zipcode",
                "Gender", "Diagnosis"]
        data_display.insert(tk.END, f"{anon_df[cols].head().to_string(index=False)}\n")

    except Exception as e:
        messagebox.showerror("Error", f"Failed to load or process file:\n{e}")

# -----------------------------
# UI Setup
# -----------------------------

root = tk.Tk()
root.title("🔒 K-Anonymity Demo")
root.geometry("700x500")
root.resizable(False, False)

title = tk.Label(root, text="K-Anonymity Privacy Tool", font=("Arial", 18, "bold"))
title.pack(pady=10)

desc = tk.Label(root, text="Upload a healthcare dataset (CSV) to apply K-Anonymity (k=3).", font=("Arial", 11))
desc.pack()

upload_btn = tk.Button(root, text="📂 Upload CSV", font=("Arial", 12), bg="#4CAF50", fg="white", command=load_file)
upload_btn.pack(pady=10)

data_display = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=80, height=20, font=("Consolas", 10))
data_display.pack(padx=10, pady=10)

root.mainloop()