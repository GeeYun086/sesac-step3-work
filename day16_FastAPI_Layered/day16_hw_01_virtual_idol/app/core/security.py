import hashlib
import secrets


def password_hash(password: str, salt: str) -> str:
    derived = hashlib.scrypt(
        password.encode(), salt=bytes.fromhex(salt), n=2**17, r=8, p=1,
        maxmem=256 * 1024 * 1024, dklen=32,
    )
    return derived.hex()


def new_password(password: str) -> tuple[str, str]:
    salt = secrets.token_hex(16)
    return salt, password_hash(password, salt)


def verify_password(password: str, salt: str, expected: str) -> bool:
    return secrets.compare_digest(password_hash(password, salt), expected)


def new_token() -> str:
    return secrets.token_urlsafe(32)


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
