import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import hashlib
import os
import pyperclip

# --------------------------
# Hash Functions
def hash_string(data: str):
    return {
        "MD5": hashlib.md5(data.encode()).hexdigest(),
        "SHA-1": hashlib.sha1(data.encode()).hexdigest(),
        "SHA-256": hashlib.sha256(data.encode()).hexdigest(),
        "SHA-512": hashlib.sha512(data.encode()).hexdigest()
    }

def hash_file(filepath: str):
    try:
        with open(filepath, "rb") as f:
            file_data = f.read()
        return {
            "MD5": hashlib.md5(file_data).hexdigest(),
            "SHA-1": hashlib.sha1(file_data).hexdigest(),
            "SHA-256": hashlib.sha256(file_data).hexdigest(),
            "SHA-512": hashlib.sha512(file_data).hexdigest()
        }
    except FileNotFoundError:
        return None

# --------------------------
# GUI Application
class HashToolApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🔒 Advanced Hash Generator & Verifier")
        self.root.geometry("850x580")
        self.root.configure(bg="#1c2331")

        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TNotebook.Tab", font=('Segoe UI', 12),
                        foreground='#bfefff', padding=[14,5],
                        background="#243040")
        style.configure("TFrame", background="#1c2331")

        tab_control = ttk.Notebook(root)
        self.string_tab = ttk.Frame(tab_control)
        self.file_tab = ttk.Frame(tab_control)
        self.batch_tab = ttk.Frame(tab_control)
        self.verify_tab = ttk.Frame(tab_control)

        tab_control.add(self.string_tab, text="🔤 String Hash")
        tab_control.add(self.file_tab, text="🗃 File Hash")
        tab_control.add(self.batch_tab, text="🗂 Batch")
        tab_control.add(self.verify_tab, text="✅ Verify")
        tab_control.pack(expand=1, fill="both")

        self.setup_string_tab()
        self.setup_file_tab()
        self.setup_batch_tab()
        self.setup_verify_tab()

    # String Hashing Tab
    def setup_string_tab(self):
        f = tk.Frame(self.string_tab, bg="#223150")
        f.pack(expand=True, fill="both", padx=30, pady=30)

        tk.Label(f, text="Hash any text:", font=("Segoe UI", 13, 'bold'),
                 fg="#bfefff", bg="#223150").pack(anchor='w', pady=(5,10))
        self.string_entry = tk.Entry(f, width=65, font=('Consolas', 11), bg="#16202c", fg="#bfefff", relief="solid", bd=1)
        self.string_entry.pack(pady=(0,8))
        tk.Button(f, text="Generate Hash", command=self.generate_string_hash,
                  font=("Segoe UI", 11), bg="#38bdf8", fg="#021018", pady=5).pack(pady=6)

        self.string_result = tk.Text(f, height=8, width=75, font=('Consolas', 10),
                                    bg="#111827", fg="#aefeff", relief="flat")
        self.string_result.pack(pady=15)

    def generate_string_hash(self):
        text = self.string_entry.get().strip()
        if not text:
            messagebox.showwarning("Input Error", "Please enter text.")
            return
        hashes = hash_string(text)
        self.string_result.delete("1.0", tk.END)
        for k, v in hashes.items():
            self.string_result.insert(tk.END, f"{k}: {v}   [Copy]\n")
        self.add_copy_buttons(self.string_result)
    
    # File Hashing Tab
    def setup_file_tab(self):
        f = tk.Frame(self.file_tab, bg="#223150")
        f.pack(expand=True, fill="both", padx=30, pady=28)

        tk.Button(f, text="Browse File...", command=self.select_file,
                  font=("Segoe UI", 11), bg="#6366f1", fg="#fff", pady=5).pack(pady=6)

        self.file_label = tk.Label(f, text="No file selected", bg="#223150", fg="#e0e7ef", font=("Segoe UI", 11))
        self.file_label.pack(pady=8)

        self.file_result = tk.Text(f, height=8, width=75, font=('Consolas', 10),
                                  bg="#111827", fg="#cdfcff", relief="flat")
        self.file_result.pack(pady=15)

    def select_file(self):
        file_path = filedialog.askopenfilename()
        if file_path:
            self.file_label.config(text=os.path.basename(file_path))
            hashes = hash_file(file_path)
            if not hashes:
                messagebox.showerror("Error", "File not found.")
                return
            self.file_result.delete("1.0", tk.END)
            for k, v in hashes.items():
                self.file_result.insert(tk.END, f"{k}: {v}   [Copy]\n")
            self.add_copy_buttons(self.file_result)

    # Batch Hashing Tab
    def setup_batch_tab(self):
        f = tk.Frame(self.batch_tab, bg="#223150")
        f.pack(expand=True, fill="both", padx=20, pady=20)

        tk.Button(f, text="Browse Files...", command=self.select_batch_files,
                  font=("Segoe UI", 11), bg="#22d3ee", fg="#021018", pady=5).pack(pady=6)
        self.batch_result = tk.Text(f, height=16, width=90, font=('Consolas', 10),
                                   bg="#111827", fg="#fbc19e", relief="flat")
        self.batch_result.pack(pady=11)
        tk.Button(f, text="Export Report", command=self.save_batch_report,
                  font=("Segoe UI", 10), bg="#64748b", fg="#fff", pady=4).pack()

    def select_batch_files(self):
        file_paths = filedialog.askopenfilenames()
        if not file_paths:
            return
        self.batch_result.delete("1.0", tk.END)
        self.batch_hashes = []
        for f in file_paths:
            h = hash_file(f)
            if h:
                info = f"{os.path.basename(f)} | MD5: {h['MD5']} | SHA-256: {h['SHA-256']}\n"
                self.batch_result.insert(tk.END, info)
                self.batch_hashes.append((f, h))

    def save_batch_report(self):
        if not hasattr(self, 'batch_hashes') or not self.batch_hashes:
            messagebox.showwarning("No Data", "No batch data to save.")
            return
        save_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if save_path:
            with open(save_path, "w") as f:
                for file, h in self.batch_hashes:
                    f.write(f"{file} | MD5: {h['MD5']} | SHA-256: {h['SHA-256']}\n")
            messagebox.showinfo("Saved", f"Batch report saved to {save_path}")

    # Hash Verification Tab
    def setup_verify_tab(self):
        f = tk.Frame(self.verify_tab, bg="#223150")
        f.pack(expand=True, fill="both", padx=30, pady=35)

        tk.Label(f, text="Enter hash value:", font=("Segoe UI", 13, 'bold'),
                 fg="#c1f8ff", bg="#223150").pack(anchor='w', pady=4)
        self.verify_entry = tk.Entry(f, width=65, font=('Consolas', 11), bg="#16202c", fg="#e5f2ff", relief="solid", bd=1)
        self.verify_entry.pack(pady=7)

        tk.Label(f, text="Choose file:", font=("Segoe UI", 13, 'bold'),
                 fg="#c1f8ff", bg="#223150").pack(anchor='w', pady=2)
        tk.Button(f, text="Browse File...", command=self.verify_file_hash,
                  font=("Segoe UI", 11), bg="#f59e0b", fg="#021018", pady=4).pack(pady=6)
        self.verify_result = tk.Label(f, text="", font=("Segoe UI", 14, "bold"),
                                     bg="#223150", fg="#fff")
        self.verify_result.pack(pady=13)

    def verify_file_hash(self):
        hash_val = self.verify_entry.get().strip()
        if not hash_val:
            messagebox.showwarning("Input Error", "Please enter hash value.")
            return
        file_path = filedialog.askopenfilename()
        if not file_path:
            return
        file_hashes = hash_file(file_path)
        if not file_hashes:
            messagebox.showerror("Error", "File not found.")
            return
        if hash_val in file_hashes.values():
            self.verify_result.config(text="✅ Hash MATCHES file.", fg="#22c55e")
        else:
            self.verify_result.config(text="❌ Hash does NOT match.", fg="#ef4444")

    # Utility to add copy button functionality
    def add_copy_buttons(self, text_widget):
        def copy_to_clipboard(event):
            line = text_widget.get("insert linestart", "insert lineend").split(":")[1].split("[")[0].strip()
            pyperclip.copy(line)
            messagebox.showinfo("Copied", f"Copied: {line}")
        text_widget.bind("<Button-1>", copy_to_clipboard)

# -------------------------- MAIN
if __name__ == "__main__":
    root = tk.Tk()
    app = HashToolApp(root)
    root.mainloop()
