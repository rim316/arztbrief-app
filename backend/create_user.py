"""
Utility script to create/update user password hash
"""

import bcrypt

# Generate hash for "demo123"
password = "demo123"
salt = bcrypt.gensalt()
hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
print(f"Password hash for '{password}':")
print(hashed.decode('utf-8'))
