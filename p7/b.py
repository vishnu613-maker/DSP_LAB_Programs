import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import base64
import binascii
import codecs
import urllib.parse
import pyperclip
import string
import re

# --- Core obfuscation helpers (same as original) ---
def b64_encode(s): return base64.b64encode(s.encode()).decode()
def b64_decode(s): 
    try: return base64.b64decode(s).decode()
    except Exception: return None
def hex_encode(s): return binascii.hexlify(s.encode()).decode()
def hex_decode(s): 
    try: return binascii.unhexlify(s).decode()
    except Exception: return None
def rot13(s): return codecs.decode(s, 'rot_13')
def url_encode(s): return urllib.parse.quote(s)
def url_decode(s): 
    try: return urllib.parse.unquote(s)
    except Exception: return None
def xor_obfuscate(s, key): 
    b = s.encode('utf-8')
    x = bytes([bb ^ key for bb in b])
    return binascii.hexlify(x).decode()
def xor_deobfuscate_from_hex(hexstr, key):
    try:
        data = binascii.unhexlify(hexstr)
        x = bytes([bb ^ key for bb in data])
        return x.decode('utf-8', errors='replace')
    except Exception: return None
def whitespace_concat(s): return " + ".join([f"'{s[i:i+3]}'" for i in range(0, len(s), 3)])
def remove_concat_marks(s):
    parts = re.findall(r"'([^']*)'", s)
    return "".join(parts) if parts else None

def printable_ratio(s): return sum(1 for c in s if c in string.printable)/len(s) if s else 0
def looks_like_base64(s): 
    s2 = s.strip()
    return len(s2)%4 == 0 and re.fullmatch(r'[A-Za-z0-9+/]+={0,2}', s2) is not None
def looks_like_hex(s): 
    s2 = s.strip()
    return re.fullmatch(r'[0-9a-fA-F]+', s2) is not None and len(s2)%2 == 0
def detection_score(s):
    score = 0
    pr = printable_ratio(s)
    if pr < 0.6: score += 30
    if looks_like_base64(s): score += 30
    if looks_like_hex(s): score += 20
    if '%' in s: score += 10
    for token in ['eval(', 'Function(', 'unescape(', 'atob(', 'btoa(']:
        if token in s: score += 10
    return int(min(100, score))

# --- Modernized GUI ---
class ObfuscationLabApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🕵️ Obfuscation Lab — Modern Edition")
        self.root.geometry("1100x700")
        self.root.configure(bg="#161b22")
        self._build_ui()

    def _build_ui(self):
        tab = ttk.Notebook(self.root)
        tab.pack(expand=1, fill='both')

        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TNotebook.Tab", font=('Segoe UI',13,'bold'), background="#222738", foreground="#bfefff", padding=[15,7])
        style.configure("TFrame", background="#161b22")

        # Obfuscate Tab
        self.tab_obs = ttk.Frame(tab)
        tab.add(self.tab_obs, text="🔒 Obfuscate")
        self.build_obs_tab(self.tab_obs)

        # Deobfuscate Tab
        self.tab_deobs = ttk.Frame(tab)
        tab.add(self.tab_deobs, text="🔑 Deobfuscate")
        self.build_deobs_tab(self.tab_deobs)

        # Detection Tab
        self.tab_detect = ttk.Frame(tab)
        tab.add(self.tab_detect, text="🔬 Detection")
        self.build_detect_tab(self.tab_detect)

    def build_obs_tab(self, f):
        left = tk.Frame(f, bg="#23283b")
        left.pack(side='left', fill='y', padx=25, pady=25)

        tk.Label(left, text="Obfuscation Input", font=("Segoe UI",13,"bold"), bg="#23283b", fg="#28d7e2").pack(pady=5)
        self.obs_in = tk.Text(left, height=5, width=40, font=("Consolas",11), bg="#161b22", fg="#cdffea", wrap="word")
        self.obs_in.pack(pady=5)
        tk.Button(left, text="Load from File", command=self.load_file, bg="#374151", fg="#cdfcff").pack(pady=3)
        tk.Button(left, text="Clear", command=lambda: self.obs_in.delete("1.0",tk.END), bg="#374151", fg="#cbd5e1").pack(pady=3)
        
        btns = tk.Frame(left, bg="#23283b")
        btns.pack(pady=8)
        tk.Label(btns, text="Obfuscate with:", font=("Segoe UI",12,"bold"), bg="#23283b", fg="#bfefff").grid(row=0,column=0,columnspan=2)
        tk.Button(btns, text="Base64", command=self.obs_b64, width=14, bg="#111827", fg="#bfefff").grid(row=1,column=0,pady=3)
        tk.Button(btns, text="Hex", command=self.obs_hex, width=14, bg="#111827", fg="#bfefff").grid(row=1,column=1,pady=3)
        tk.Button(btns, text="ROT13", command=self.obs_rot13, width=14, bg="#111827", fg="#bfefff").grid(row=2,column=0,pady=3)
        tk.Button(btns, text="XOR (key)", command=self.obs_xor, width=14, bg="#111827", fg="#bfefff").grid(row=2,column=1,pady=3)
        tk.Button(btns, text="URL Encode", command=self.obs_url, width=14, bg="#111827", fg="#bfefff").grid(row=3,column=0,pady=3)
        tk.Button(btns, text="Whitespace/Concat", command=self.obs_concat, width=14, bg="#111827", fg="#bfefff").grid(row=3,column=1,pady=3)

        self.xor_key = tk.IntVar(value=42)
        tk.Label(btns, text="XOR key:", bg="#23283b", fg="#aefeff").grid(row=4, column=0, pady=3)
        tk.Entry(btns, textvariable=self.xor_key, width=6).grid(row=4, column=1, pady=3)

        mid = tk.Frame(f, bg="#111827")
        mid.pack(side='left', fill='both', expand=True, padx=18, pady=18)
        tk.Label(mid, text="Obfuscated Output", font=("Segoe UI",13,"bold"), bg="#111827", fg="#bfefff").pack(pady=4)
        self.obs_out = tk.Text(mid, height=10, font=("Consolas", 11), bg="#23283b", fg="#34d399", wrap="word")
        self.obs_out.pack(fill='x', expand=False,pady=(0,9))
        tk.Button(mid, text='📋 Copy Output', command=lambda: pyperclip.copy(self.obs_out.get("1.0",tk.END).strip()), bg="#10b981", fg="#021018").pack(anchor='e')
        self.status_box = tk.Text(mid, height=4, width=58, bg="#23283b", fg="#fed879", font=("Consolas",10), relief='flat')
        self.status_box.pack(pady=7)
        self.status_box.insert(tk.END,"Status and info messages will appear here.")

    def obs_b64(self):
        s = self.obs_in.get("1.0", tk.END).strip()
        out = b64_encode(s) if s else ""
        self.obs_out.delete("1.0", tk.END)
        self.obs_out.insert(tk.END, out)
        self.status_box.delete("1.0", tk.END)
        self.status_box.insert(tk.END, f"Base64 encoded. Score: {detection_score(out)}, Ratio: {printable_ratio(out):.2f}")

    def obs_hex(self):
        s = self.obs_in.get("1.0", tk.END).strip()
        out = hex_encode(s) if s else ""
        self.obs_out.delete("1.0", tk.END)
        self.obs_out.insert(tk.END, out)
        self.status_box.delete("1.0", tk.END)
        self.status_box.insert(tk.END, f"Hex encoded. Score: {detection_score(out)}")

    def obs_rot13(self):
        s = self.obs_in.get("1.0", tk.END).strip()
        out = rot13(s)
        self.obs_out.delete("1.0", tk.END)
        self.obs_out.insert(tk.END, out)
        self.status_box.delete("1.0", tk.END)
        self.status_box.insert(tk.END, "ROT13 applied.")

    def obs_xor(self):
        s = self.obs_in.get("1.0", tk.END).strip()
        key = self.xor_key.get()
        out = xor_obfuscate(s, key) if s else ""
        self.obs_out.delete("1.0", tk.END)
        self.obs_out.insert(tk.END, out)
        self.status_box.delete("1.0", tk.END)
        self.status_box.insert(tk.END, f"XOR obfuscated with key {key}. Hex length {len(out)}")

    def obs_url(self):
        s = self.obs_in.get("1.0", tk.END).strip()
        out = url_encode(s)
        self.obs_out.delete("1.0", tk.END)
        self.obs_out.insert(tk.END, out)
        self.status_box.delete("1.0", tk.END)
        self.status_box.insert(tk.END, f"URL-encoded. Score: {detection_score(out)}")

    def obs_concat(self):
        s = self.obs_in.get("1.0", tk.END).strip()
        out = whitespace_concat(s)
        self.obs_out.delete("1.0", tk.END)
        self.obs_out.insert(tk.END, out)
        self.status_box.delete("1.0", tk.END)
        self.status_box.insert(tk.END, "Whitespace + concat obfuscation applied.")

    def load_file(self):
        path = filedialog.askopenfilename()
        if path:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    self.obs_in.delete("1.0", tk.END)
                    self.obs_in.insert(tk.END, f.read())
                    self.status_box.delete("1.0", tk.END)
                    self.status_box.insert(tk.END, f"Loaded file: {path}")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def build_deobs_tab(self, f):
        left = tk.Frame(f, bg="#23283b")
        left.pack(side='left', fill='y', padx=28, pady=28)
        tk.Label(left, text="Deobfuscation Input (string)", font=("Segoe UI",13,"bold"), bg="#23283b", fg="#38bdf8").pack()
        self.deobs_in = tk.Text(left, height=5, width=40, font=("Consolas",11), bg="#161b22", fg="#dbeafe")
        self.deobs_in.pack(pady=7)
        tk.Button(left, text="Load Output from Obfuscate Tab", command=self.load_from_obs, bg="#374151", fg="#10b981").pack(pady=7)

        mid = tk.Frame(f, bg="#111827")
        mid.pack(side='left', fill='both', expand=True, padx=15, pady=15)
        tk.Label(mid, text="Deobfuscated Results", font=("Segoe UI",13,"bold"), bg="#111827", fg="#fff").pack(pady=3)
        self.deobs_msg = tk.Text(mid, height=16, font=("Consolas",11), bg="#23283b", fg="#fbbf24")
        self.deobs_msg.pack(fill='x', expand=False)
        btnrow = tk.Frame(mid, bg="#23283b")
        btnrow.pack(pady=8)
        tk.Button(btnrow, text="Try Base64", command=self.de_b64, bg="#ec4899", fg="#fff", width=12).grid(row=0,column=0,padx=3)
        tk.Button(btnrow, text="Try Hex", command=self.de_hex, bg="#22d3ee", fg="#16405c", width=12).grid(row=0,column=1,padx=3)
        tk.Button(btnrow, text="Try ROT13", command=self.de_rot13, bg="#4ade80", fg="#022317", width=12).grid(row=0,column=2,padx=3)
        tk.Button(btnrow, text="Try URL Decode", command=self.de_url, bg="#f59e0b", fg="#1e293b", width=12).grid(row=0,column=3,padx=3)
        tk.Button(btnrow, text="Try Concat Remove", command=self.de_concat, bg="#a3e635", fg="#1a1b22", width=16).grid(row=1,column=0,columnspan=2,padx=3,pady=2)
        tk.Button(btnrow, text="Try XOR Brute-Force", command=self.de_xor_brute, bg="#0ea5e9", fg="#fff", width=16).grid(row=1,column=2,columnspan=2,padx=3,pady=2)

    def load_from_obs(self):
        self.deobs_in.delete("1.0", tk.END)
        self.deobs_in.insert(tk.END, self.obs_out.get("1.0", tk.END))

    def de_b64(self):
        s = self.deobs_in.get("1.0", tk.END).strip()
        res = b64_decode(s)
        self.deobs_msg.insert(tk.END, "[Base64 Decode] " + (res[:200] if res else "Failed") + "\n")

    def de_hex(self):
        s = self.deobs_in.get("1.0", tk.END).strip()
        res = hex_decode(s)
        self.deobs_msg.insert(tk.END, "[Hex Decode] " + (res[:200] if res else "Failed") + "\n")

    def de_rot13(self):
        s = self.deobs_in.get("1.0", tk.END).strip()
        out = rot13(s)
        self.deobs_msg.insert(tk.END, "[ROT13] " + out[:200] + "\n")

    def de_url(self):
        s = self.deobs_in.get("1.0", tk.END).strip()
        res = url_decode(s)
        self.deobs_msg.insert(tk.END, "[URLDecode] " + (res[:200] if res else "Failed") + "\n")

    def de_concat(self):
        s = self.deobs_in.get("1.0", tk.END).strip()
        res = remove_concat_marks(s)
        self.deobs_msg.insert(tk.END, "[Concat Remove] " + (res if res else "Not found") + "\n")

    def de_xor_brute(self):
        s = self.deobs_in.get("1.0", tk.END).strip()
        results = []
        for k in range(256):
            try:
                out = xor_deobfuscate_from_hex(s, k)
                if out and printable_ratio(out) > 0.7 and ' ' in out:
                    results.append((k, out[:150]))
            except Exception: continue
        for k, out in results[:6]:
            self.deobs_msg.insert(tk.END, f"[XOR {k}] {out}\n")
        if not results:
            self.deobs_msg.insert(tk.END, "[XOR] No readable results\n")

    def build_detect_tab(self, f):
        frame = tk.Frame(f, bg="#23283b")
        frame.pack(expand=True, fill='both', padx=30, pady=30)
        tk.Label(frame, text="Obfuscation Detection", font=("Segoe UI",15,"bold"), bg="#23283b", fg="#f59e0b").pack(pady=4)
        self.detect_in = tk.Text(frame, height=4, width=75, font=("Consolas",11), bg="#111827", fg="#cbd5e1")
        self.detect_in.pack(pady=8)
        tk.Button(frame, text="Detect Obfuscation", command=self.run_detect, bg="#16a34a", fg="#fff").pack(pady=6)
        self.detect_res = tk.Label(frame, text="", font=("Segoe UI",12,"bold"), bg="#23283b", fg="#fbbf24")
        self.detect_res.pack(pady=11)

    def run_detect(self):
        s = self.detect_in.get("1.0", tk.END).strip()
        score = detection_score(s)
        ratio = printable_ratio(s)
        kinds = []
        if looks_like_base64(s): kinds.append("base64")
        if looks_like_hex(s): kinds.append("hex")
        msg = f"Detection Score: {score} / 100\nPrintable Ratio: {ratio:.2f}\nLikely types: {', '.join(kinds) if kinds else 'Unknown'}"
        self.detect_res.config(text=msg)

# --- MAIN ---
if __name__ == "__main__":
    tk_root = tk.Tk()
    app = ObfuscationLabApp(tk_root)
    tk_root.mainloop()
