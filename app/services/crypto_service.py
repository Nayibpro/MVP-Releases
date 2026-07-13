import base64
import os
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

class CryptoService:
    ITERATIONS = 600_000

    @classmethod
    def _derive_key(cls, password: str, salt: bytes) -> bytes:
        if len(password) < 8:
            raise ValueError("La contraseña maestra debe tener al menos 8 caracteres.")
        return PBKDF2HMAC(
            algorithm=hashes.SHA256(), length=32, salt=salt,
            iterations=cls.ITERATIONS
        ).derive(password.encode("utf-8"))

    @classmethod
    def encrypt(cls, plaintext: str, password: str) -> dict[str, str]:
        salt, nonce = os.urandom(16), os.urandom(12)
        ciphertext = AESGCM(cls._derive_key(password, salt)).encrypt(
            nonce, plaintext.encode("utf-8"), None
        )
        return {
            "ciphertext": base64.b64encode(ciphertext).decode(),
            "salt": base64.b64encode(salt).decode(),
            "nonce": base64.b64encode(nonce).decode(),
        }

    @classmethod
    def decrypt(cls, ciphertext: str, salt: str, nonce: str, password: str) -> str:
        plaintext = AESGCM(cls._derive_key(password, base64.b64decode(salt))).decrypt(
            base64.b64decode(nonce), base64.b64decode(ciphertext), None
        )
        return plaintext.decode("utf-8")
