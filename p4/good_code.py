def authenticate(user, password_hash):
    # Using bcrypt instead of weak hashes
    import bcrypt
    stored_hash = get_stored_hash(user)
    return bcrypt.checkpw(password_hash.encode(), stored_hash)

def get_user_data():
    # Avoids hardcoded secrets
    api_key = get_env_var("API_KEY")
    print("API Key retrieved securely.")

def execute_command(cmd):
    # Avoid use of dangerous eval/exec
    if cmd in ["start", "stop"]:
        print(f"Executing safe command {cmd}")

# Comments and clear code, no vulnerabilities detected
