from flask import Flask, request, jsonify
from flask_jwt_extended import JWTManager, create_access_token, jwt_required

app = Flask(__name__)
app.config['JWT_SECRET_KEY'] = 'super-secret-key'  # Use strong secret in production
jwt = JWTManager(app)

# Dummy user
USER_DATA = {'username': 'user1', 'password': 'password123'}

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data or data.get('username') != USER_DATA['username'] or data.get('password') != USER_DATA['password']:
        return jsonify({"msg": "Bad username or password"}), 401
    access_token = create_access_token(identity=USER_DATA['username'])
    return jsonify(access_token=access_token)

@app.route('/secure-data', methods=['GET'])
@jwt_required()
def secure_data():
    return jsonify(msg="Secure data accessed with valid token.")

if __name__ == '__main__':
    app.run(debug=True)




# curl -X POST http://127.0.0.1:5000/login -H "Content-Type: application/json" -d "{\"username\":\"user1\",\"password\":\"password123\"}"

# curl -X GET http://127.0.0.1:5000/secure-data -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTc1OTczNDA1MywianRpIjoiMmIyMzRhYjctYzEwMS00NWQ5LWJhZjEtNzZjMjM3ZTk4NjQ0IiwidHlwZSI6ImFjY2VzcyIsInN1YiI6InVzZXIxIiwibmJmIjoxNzU5NzM0MDUzLCJjc3JmIjoiMmVkODEyMTktYzI4My00ZjU5LWI3YzQtOWE3YWZkZWVmZjlmIiwiZXhwIjoxNzU5NzM0OTUzfQ.wCAkg4li3RRKYlPPmibIXTSpvv9uFtqS5MaJJLUXr6c"
