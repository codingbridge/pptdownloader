import json
import os
import getpass
from werkzeug.security import generate_password_hash

USERS_FILE = 'users.json'

def main():
    print("--- Remote Control User Management ---")
    
    users = {}
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'r') as f:
            try:
                users = json.load(f)
            except json.JSONDecodeError:
                print(f"Warning: {USERS_FILE} is corrupted. Creating a new one.")
                users = {}
                
    username = input("Enter new or existing username: ").strip()
    if not username:
        print("Username cannot be empty.")
        return
        
    password = getpass.getpass("Enter password: ")
    if not password:
        print("Password cannot be empty.")
        return
        
    # Hash the password
    hashed_password = generate_password_hash(password)
    users[username] = hashed_password
    
    # Save to file
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=4)
        
    print(f"User '{username}' has been successfully added/updated in {USERS_FILE}.")

if __name__ == '__main__':
    main()
