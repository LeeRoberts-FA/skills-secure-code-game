# Welcome to Secure Code Game Season-1/Level-5!

# This is the last level of our first season, good luck!

import secrets
import os
import bcrypt

class Random_generator:

    # generates a random token
    def generate_token(self, length=8, alphabet=(
    '0123456789'
    'abcdefghijklmnopqrstuvwxyz'
    'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    )):
        return ''.join(secrets.choice(alphabet) for _ in range(length))

    # generates salt
    def generate_salt(self, rounds=12):
        return bcrypt.gensalt(rounds=rounds)

class SHA256_hasher:
    """Historical API name only; use bcrypt directly, without fast prehashing."""
    def password_hash(self, password, salt):
        encoded = password.encode('utf-8')
        if len(encoded) > 72:
            raise ValueError('Password exceeds bcrypt 72-byte limit')
        return bcrypt.hashpw(encoded, salt).decode('ascii')

    def password_verification(self, password, password_hash):
        try:
            encoded = password.encode('utf-8')
            if len(encoded) > 72:
                return False
            return bcrypt.checkpw(encoded, password_hash.encode('ascii'))
        except (ValueError, TypeError, AttributeError):
            return False

class MD5_hasher:
    # Compatibility name for the exercise API only. Never generate MD5 hashes.
    def password_hash(self, password):
        return SHA256_hasher().password_hash(password, bcrypt.gensalt())

    def password_verification(self, password, password_hash):
        try:
            return SHA256_hasher().password_verification(password, password_hash)
        except (ValueError, TypeError):
            return False

# a collection of sensitive secrets necessary for the software to operate
PRIVATE_KEY = os.environ.get('PRIVATE_KEY')
PUBLIC_KEY = os.environ.get('PUBLIC_KEY')
SECRET_KEY = os.environ.get('SECRET_KEY')
PASSWORD_HASHER = 'SHA256_hasher'


# Contribute new levels to the game in 3 simple steps!
# Read our Contribution Guideline at github.com/skills/secure-code-game/blob/main/CONTRIBUTING.md