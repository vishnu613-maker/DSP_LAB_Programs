import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import pandas as pd
import re
import json

# ---------- PII Detection Function ----------
def detect_pii(text):
    patterns = {
        "Email": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-z]{2,}",
        "Phone": r"\b\d{10}\b",
        "Aadhar": r"\b\d{4}\s\d{4}\s\d{4}\b",
        "PAN": r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
        "Name": r"\b[A-Z][a-z]+\s[A-Z][a-z]+\b",
    }

    pii_found = {}
    for key, pattern in patterns.items():
        matches = re.findall(pattern, text)
        if matches:
            pii_found[key] = matches
    return pii_found

# ---------- Load & Analyze File ----------
def load_file():
    file_path = filedialog.askopenfilename(
        filetypes=[("CSV files", ".csv"), ("JSON files", ".json"), ("Text files", "*.txt")]
    )
    if not file_path:
        return

    try:
        ext = file_path.split(".")[-1].lower()
        text_data = ""

        if ext == "csv":
            data = pd.read_csv(file_path)
            text_data = " ".join(data.astype(str).values.flatten())
            data_type = "Structured"
        elif ext == "json":
            data = pd.read_json(file_path)
            text_data = json.dumps(data.to_dict())
            data_type = "Structured"
        elif ext == "txt":
            with open(file_path, "r", encoding="utf-8") as f:
                text_data = f.read()
            data_type = "Unstructured"
        else:
            messagebox.showerror("Error", "Unsupported file type.")
            return

        pii_results = detect_pii(text_data)
        data_state = "At-Rest (File on Disk)"

        result_text.delete(1.0, tk.END)
        result_text.insert(tk.END, f"📘 Data Classification Report\n")
        result_text.insert(tk.END, f"---------------------------------\n")
        result_text.insert(tk.END, f"Data Type : {data_type}\n")
        result_text.insert(tk.END, f"Data State: {data_state}\n\n")
        result_text.insert(tk.END, "🔍 Detected PII Elements:\n")

        if pii_results:
            for key, values in pii_results.items():
                result_text.insert(tk.END, f"{key}: {values}\n")
        else:
            result_text.insert(tk.END, "✅ No PII Detected.\n")

    except Exception as e:
        messagebox.showerror("Error", f"Failed to read file: {e}")

# ---------- Basic UI (Tkinter) ----------
root = tk.Tk()
root.title("🔍 PII Data Classifier")
root.geometry("650x450")
root.resizable(False, False)

title_label = tk.Label(root, text="PII Data Classifier", font=("Arial", 18, "bold"))
title_label.pack(pady=10)

desc_label = tk.Label(root, text="Upload a CSV, JSON, or TXT file to detect Personally Identifiable Information.")
desc_label.pack()

upload_btn = tk.Button(root, text="📂 Upload File", font=("Arial", 12), bg="#4CAF50", fg="white", command=load_file)
upload_btn.pack(pady=10)

result_text = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=75, height=20, font=("Consolas", 10))
result_text.pack(padx=10, pady=10)

root.mainloop()