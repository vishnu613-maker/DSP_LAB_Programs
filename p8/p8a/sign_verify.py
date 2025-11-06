import tkinter as tk
from tkinter import filedialog, ttk
import base64
import os
import pyperclip

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.exceptions import InvalidSignature


def generate_rsa_keypair(key_size=2048):
    priv = rsa.generate_private_key(public_exponent=65537, key_size=key_size)
    pub = priv.public_key()
    return priv, pub


def private_key_to_pem(private_key, password: bytes = None):
    enc = serialization.BestAvailableEncryption(password) if password else serialization.NoEncryption()
    return private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=enc
    )


def public_key_to_pem(public_key):
    return public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )


def load_private_key_from_pem(pem_bytes, password: bytes = None):
    return serialization.load_pem_private_key(pem_bytes, password=password)


def load_public_key_from_pem(pem_bytes):
    return serialization.load_pem_public_key(pem_bytes)


def sign_bytes(private_key, data: bytes, hash_algo=hashes.SHA256()):
    signature = private_key.sign(
        data,
        padding.PSS(mgf=padding.MGF1(hash_algo), salt_length=padding.PSS.MAX_LENGTH),
        hash_algo
    )
    return signature


def verify_bytes(public_key, signature: bytes, data: bytes, hash_algo=hashes.SHA256()):
    public_key.verify(
        signature,
        data,
        padding.PSS(mgf=padding.MGF1(hash_algo), salt_length=padding.PSS.MAX_LENGTH),
        hash_algo
    )


class RSAAppModern:
    def __init__(self, root):
        self.root = root
        self.root.title("RSA Digital Signature Tool (Modern UI)")
        self.root.configure(bg="#121826")
        self.root.geometry("900x650")
        self.private_key = None
        self.public_key = None
        self.file_to_sign = None
        self.file_to_verify = None
        self.last_signature_bytes = None

        # Layout frames
        self.control_panel = tk.Frame(root, bg="#1f253c", width=220)
        self.control_panel.pack(side='left', fill='y', padx=10, pady=10)
        self.control_panel.pack_propagate(False)

        self.main_panel = tk.Frame(root, bg="#19202f")
        self.main_panel.pack(side='right', fill='both', expand=True, padx=10, pady=10)

        self.status_bar = tk.Label(root, bg="#0d1117", fg="#8ab4f8", text="Load or generate keys to start.", anchor='w', font=("Segoe UI", 10))
        self.status_bar.pack(side='bottom', fill='x')

        self.build_control_panel()
        self.build_sign_verify_area()

    def build_control_panel(self):
        tk.Label(self.control_panel, text="Key Management", bg="#1f253c", fg="#a3b8ef", font=("Segoe UI", 14, "bold")).pack(pady=(8,12))

        tk.Label(self.control_panel, text="Key Size", bg="#1f253c", fg="#d1d9ff", font=("Segoe UI", 11)).pack(anchor='w', padx=15)
        self.keysize_var = tk.IntVar(value=2048)
        keysize_cb = ttk.Combobox(self.control_panel, textvariable=self.keysize_var, values=[2048, 3072, 4096], width=18)
        keysize_cb.pack(padx=15, pady=4)

        tk.Button(self.control_panel, text="Generate Keys", bg="#3b82f6", fg="white", font=("Segoe UI", 11, "bold"),
                  command=self.generate_keys).pack(fill='x', padx=15, pady=(12,5))

        tk.Button(self.control_panel, text="Save Private Key", font=("Segoe UI", 10),
                  command=self.save_private_key).pack(fill='x', padx=15, pady=4)
        tk.Button(self.control_panel, text="Save Public Key", font=("Segoe UI", 10),
                  command=self.save_public_key).pack(fill='x', padx=15, pady=4)

        tk.Button(self.control_panel, text="Load Private Key", font=("Segoe UI", 10),
                  command=self.load_private_key).pack(fill='x', padx=15, pady=10)
        tk.Button(self.control_panel, text="Load Public Key", font=("Segoe UI", 10),
                  command=self.load_public_key).pack(fill='x', padx=15, pady=4)

        tk.Label(self.control_panel, text="Hash Algorithm", bg="#1f253c", fg="#d1d9ff", font=("Segoe UI", 11)).pack(anchor='w', padx=15, pady=(20,0))
        self.hash_var = tk.StringVar(value="SHA256")
        ttk.Combobox(self.control_panel, textvariable=self.hash_var, values=["SHA256", "SHA384", "SHA512"], width=18).pack(padx=15, pady=4)

    def build_sign_verify_area(self):
        # Use paned window for sign and verify stacked vertically
        pw = tk.PanedWindow(self.main_panel, orient=tk.VERTICAL, sashrelief='raised', bg="#19202f", sashwidth=6)
        pw.pack(fill='both', expand=True)

        # Sign Frame
        sign_frame = tk.LabelFrame(pw, text="🖊️ Sign - Create Signature", bg="#19202f", fg="#94aaff", font=("Segoe UI", 12, "bold"), padx=10, pady=10)
        pw.add(sign_frame)

        tk.Label(sign_frame, text="Text to sign:", bg="#19202f", fg="#cbd7ff", font=("Segoe UI", 10)).pack(anchor='w')
        self.sign_text = tk.Text(sign_frame, height=8, bg="#121826", fg="#e1e8ff", font=("Consolas", 11))
        self.sign_text.pack(fill='x', pady=6)

        tk.Button(sign_frame, text="Select file to sign", command=self.select_file_to_sign,
                  bg="#3b82f6", fg="white", font=("Segoe UI", 10)).pack(anchor='w', pady=(0,10))

        btnframe = tk.Frame(sign_frame, bg="#19202f")
        btnframe.pack(fill='x', pady=4)
        tk.Button(btnframe, text="Sign", command=self.sign_action, bg="#2563eb", fg="white").pack(side='left', padx=4)
        tk.Button(btnframe, text="Copy Signature", command=self.copy_signature).pack(side='left', padx=4)
        tk.Button(btnframe, text="Save Signature", command=self.save_signature).pack(side='left', padx=4)
        tk.Button(btnframe, text="Clear", command=self.clear_sign_inputs).pack(side='left', padx=4)

        tk.Label(sign_frame, text="Signature (base64):", bg="#19202f", fg="#cbd7ff", font=("Segoe UI", 10)).pack(anchor='w', pady=(12,0))
        self.signature_box = tk.Text(sign_frame, height=6, bg="#121826", fg="#afffaf", font=("Consolas", 11))
        self.signature_box.pack(fill='both', expand=True, pady=6)

        # Verify Frame
        verify_frame = tk.LabelFrame(pw, text="🔍 Verify - Validate Signature", bg="#19202f", fg="#94aaff", font=("Segoe UI", 12, "bold"), padx=10, pady=10)
        pw.add(verify_frame)

        tk.Label(verify_frame, text="Text to verify:", bg="#19202f", fg="#cbd7ff", font=("Segoe UI", 10)).pack(anchor='w')
        self.verify_text = tk.Text(verify_frame, height=8, bg="#121826", fg="#e1e8ff", font=("Consolas", 11))
        self.verify_text.pack(fill='x', pady=6)

        tk.Button(verify_frame, text="Select file to verify", command=self.select_file_to_verify,
                  bg="#3b82f6", fg="white", font=("Segoe UI", 10)).pack(anchor='w', pady=(0,10))

        tk.Label(verify_frame, text="Signature (base64):", bg="#19202f", fg="#cbd7ff", font=("Segoe UI", 10)).pack(anchor='w')
        self.verify_sig_entry = tk.Entry(verify_frame, width=80, font=("Consolas", 11))
        self.verify_sig_entry.pack(fill='x', pady=6)

        vbtnframe = tk.Frame(verify_frame, bg="#19202f")
        vbtnframe.pack(fill='x', pady=6)
        tk.Button(vbtnframe, text="Verify", command=self.verify_action, bg="#ef4444", fg="white").pack(side='left', padx=4)
        tk.Button(vbtnframe, text="Paste Sig (clipboard)", command=self.paste_signature).pack(side='left', padx=4)
        tk.Button(vbtnframe, text="Clear", command=self.clear_verify_inputs).pack(side='left', padx=4)

        self.verify_result_label = tk.Label(verify_frame, text="Result: -", bg="#19202f", fg="white", font=("Segoe UI", 12, "bold"))
        self.verify_result_label.pack(pady=8)

    def generate_keys(self):
        k = self.keysize_var.get()
        if k not in (2048, 3072, 4096):
            self.status("Choose 2048, 3072, or 4096 key size")
            return
        self.status("Generating RSA key pair (this may take a moment)...")
        try:
            priv, pub = generate_rsa_keypair(key_size=k)
            self.private_key = priv
            self.public_key = pub
            self.status(f"Generated RSA key pair ({k} bits).")
        except Exception as e:
            self.status(f"Key generation failed: {e}")

    def save_private_key(self):
        if not self.private_key:
            self.status("No private key loaded or generated.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".pem", filetypes=[("PEM files","*.pem"),("All files","*.*")])
        if not path:
            return
        pem = private_key_to_pem(self.private_key, password=None)
        with open(path, "wb") as f:
            f.write(pem)
        self.status(f"Private key saved to {path}")

    def save_public_key(self):
        if not self.public_key:
            self.status("No public key loaded or generated.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".pem", filetypes=[("PEM files","*.pem"),("All files","*.*")])
        if not path:
            return
        pem = public_key_to_pem(self.public_key)
        with open(path, "wb") as f:
            f.write(pem)
        self.status(f"Public key saved to {path}")

    def load_private_key(self):
        path = filedialog.askopenfilename(filetypes=[("PEM files","*.pem"),("All files","*.*")])
        if not path:
            return
        try:
            with open(path, "rb") as f:
                data = f.read()
            key = load_private_key_from_pem(data, password=None)
            self.private_key = key
            self.public_key = key.public_key()
            self.status(f"Loaded private key from {path}.")
        except Exception as e:
            self.status(f"Failed to load private key: {e}")

    def load_public_key(self):
        path = filedialog.askopenfilename(filetypes=[("PEM files","*.pem"),("All files","*.*")])
        if not path:
            return
        try:
            with open(path, "rb") as f:
                data = f.read()
            key = load_public_key_from_pem(data)
            self.public_key = key
            self.status(f"Loaded public key from {path}")
        except Exception as e:
            self.status(f"Failed to load public key: {e}")

    def select_file_to_sign(self):
        path = filedialog.askopenfilename()
        if not path:
            return
        self.file_to_sign = path
        self.status(f"File to sign: {os.path.basename(path)}")

    def sign_action(self):
        if not self.private_key:
            self.status("Load or generate a private key before signing.")
            return
        data_bytes = None
        if self.file_to_sign:
            try:
                with open(self.file_to_sign, "rb") as f:
                    data_bytes = f.read()
            except Exception as e:
                self.status(f"Failed to read file: {e}")
                return
        else:
            txt = self.sign_text.get("1.0", tk.END).encode('utf-8')
            if not txt.strip():
                self.status("Enter text or select a file to sign.")
                return
            data_bytes = txt

        hash_algo = self._get_hash_algo()
        try:
            sig = sign_bytes(self.private_key, data_bytes, hash_algo=hash_algo)
            sig_b64 = base64.b64encode(sig).decode('utf-8')
            self.signature_box.delete("1.0", tk.END)
            self.signature_box.insert(tk.END, sig_b64)
            self.last_signature_bytes = sig
            self.status("Data signed successfully.")
        except Exception as e:
            self.status(f"Signing failed: {e}")

    def copy_signature(self):
        sig = self.signature_box.get("1.0", tk.END).strip()
        if not sig:
            self.status("No signature to copy.")
            return
        pyperclip.copy(sig)
        self.status("Signature copied to clipboard.")

    def save_signature(self):
        sig = self.signature_box.get("1.0", tk.END).strip()
        if not sig:
            self.status("No signature to save.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".sig", filetypes=[("Signature files","*.sig"),("All files","*.*")])
        if not path:
            return
        try:
            with open(path, "w", encoding='utf-8') as f:
                f.write(sig)
            self.status(f"Signature saved to {path}")
        except Exception as e:
            self.status(f"Failed to save signature: {e}")

    def clear_sign_inputs(self):
        self.sign_text.delete("1.0", tk.END)
        self.signature_box.delete("1.0", tk.END)
        self.file_to_sign = None
        self.last_signature_bytes = None
        self.status("Sign inputs cleared.")

    def select_file_to_verify(self):
        path = filedialog.askopenfilename()
        if not path:
            return
        self.file_to_verify = path
        self.status(f"File to verify: {os.path.basename(path)}")

    def paste_signature(self):
        try:
            text = pyperclip.paste()
            self.verify_sig_entry.delete(0, tk.END)
            self.verify_sig_entry.insert(0, text)
            self.status("Pasted signature from clipboard.")
        except Exception:
            self.status("Could not read clipboard.")

    def verify_action(self):
        if not self.public_key:
            self.status("Load a public key (or private key) before verifying.")
            return

        sig_b64 = self.verify_sig_entry.get().strip()
        if not sig_b64:
            self.status("Enter or paste a base64 signature to verify.")
            return

        try:
            sig_bytes = base64.b64decode(sig_b64)
        except Exception:
            self.status("Signature is not valid base64.")
            return

        if self.file_to_verify:
            try:
                with open(self.file_to_verify, "rb") as f:
                    data_bytes = f.read()
            except Exception as e:
                self.status(f"Failed to read file: {e}")
                return
        else:
            data_bytes = self.verify_text.get("1.0", tk.END).encode('utf-8')
            if not data_bytes.strip():
                self.status("Enter text or select a file to verify.")
                return

        hash_algo = self._get_hash_algo()
        try:
            verify_bytes(self.public_key, sig_bytes, data_bytes, hash_algo=hash_algo)
            self.verify_result_label.config(text="Result: ✅ Signature is VALID", fg="#22c55e")
            self.status("Signature verified: VALID.")
        except InvalidSignature:
            self.verify_result_label.config(text="Result: ❌ Signature is INVALID", fg="#ef4444")
            self.status("Signature verification failed: INVALID.")
        except Exception as e:
            self.verify_result_label.config(text="Result: ❌ Error during verification", fg="#ef4444")
            self.status(f"Verification error: {e}")

    def clear_verify_inputs(self):
        self.verify_text.delete("1.0", tk.END)
        self.verify_sig_entry.delete(0, tk.END)
        self.file_to_verify = None
        self.verify_result_label.config(text="Result: -", fg="white")
        self.status("Verify inputs cleared.")

    def _get_hash_algo(self):
        name = self.hash_var.get()
        if name == "SHA384":
            return hashes.SHA384()
        if name == "SHA512":
            return hashes.SHA512()
        return hashes.SHA256()

    def status(self, text: str):
        self.status_bar.config(text=text)


if __name__ == "__main__":
    root = tk.Tk()
    app = RSAAppModern(root)
    root.mainloop()
