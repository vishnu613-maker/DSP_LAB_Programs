import hashlib
import random
import time
from cryptography.fernet import Fernet

print("=== CIA Triad Simulation ===\n")

# ------------------ Confidentiality ------------------
print("1️⃣ Confidentiality")
user_message = input("Enter a secret message to encrypt: ").strip()

if user_message:
    data = user_message.encode()

    # Generate secret key
    key = Fernet.generate_key()
    cipher = Fernet(key)

    # Encrypt
    encrypted = cipher.encrypt(data)
    print(f"Encrypted data: {encrypted}")

    # Decrypt
    decrypted = cipher.decrypt(encrypted)
    print(f"Decrypted data (authorized): {decrypted}")

    # Unauthorized access attempt
    fake_key = Fernet(Fernet.generate_key())
    try:
        fake_key.decrypt(encrypted)
    except Exception as e:
        print(f"Unauthorized access blocked: {e}")

    # ------------------ Integrity ------------------
    print("\n2️⃣ Integrity")

    # Compute original hash
    original_hash = hashlib.sha256(data).hexdigest()
    print(f"Original hash: {original_hash}")

    # Tamper option
    tamper = input("Simulate data tampering? (y/n): ").strip().lower() == "y"
    if tamper:
        tampered_data = data[:-1] + b"x" if len(data) > 0 else data
    else:
        tampered_data = data

    tampered_hash = hashlib.sha256(tampered_data).hexdigest()
    print(f"Tampered hash: {tampered_hash}")

    if original_hash == tampered_hash:
        print("Data integrity verified ✅")
    else:
        print("Data integrity compromised ❌")

    # ------------------ Availability ------------------
    print("\n3️⃣ Availability")

    def access_service():
        """Simulate a service that randomly fails"""
        if random.random() < 0.3:
            raise Exception("Server down!")
        return "Service data retrieved successfully"

    try:
        attempts = int(input("Number of service access attempts (1-10): ").strip())
        attempts = max(1, min(attempts, 10))
    except ValueError:
        attempts = 5

    for attempt in range(1, attempts + 1):
        try:
            result = access_service()
            print(f"Attempt {attempt}: Success -> {result}")
        except Exception as e:
            print(f"Attempt {attempt}: Failed -> {e}")
        time.sleep(0.5)
else:
    print("No message entered.")
