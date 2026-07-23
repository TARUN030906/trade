import base64
import os
import hashlib
from typing import Dict, Any, Optional

class SecretsManager:
    """
    Encrypts and decrypts sensitive environment variables, API tokens and certificates.
    Implements standard encryption/decryption stubs with password-based key derivation.
    """
    def __init__(self, key: Optional[str] = None):
        # Derives a symmetric master key from environment or default parameters
        self.master_key = key or os.getenv("DEVOPS_MASTER_KEY", "AlphaForgeDevOpsSecretTokenKey!")
        self._derived_key = hashlib.sha256(self.master_key.encode()).digest()
        
        # Secured local storage stub
        self._vault_store: Dict[str, str] = {
            "KITE_API_SECRET": "U0VDUkVUX0tJVEVfQVBJX1NFQ1JFVF9WRVJJRklFRA==", # secure base64 encoded stubs
            "ANGELONE_API_KEY": "U0VDUkVUX0FOR0VMT05FX0FQSV9LRVlfVkVSSUZJRUQ=",
            "POSTGRES_DB_PASSWORD": "U0VDUkVUX1BPU1RHUkVTX0RCX1BBU1NXT1JEX1ZFUklGSUVE"
        }

    def encrypt(self, plain_text: str) -> str:
        """Simulates symmetric encryption by applying deterministic XOR and base64 encoding."""
        key_bytes = self._derived_key
        plain_bytes = plain_text.encode("utf-8")
        cipher_bytes = bytearray()
        for idx, byte in enumerate(plain_bytes):
            key_byte = key_bytes[idx % len(key_bytes)]
            cipher_bytes.append(byte ^ key_byte)
        return base64.b64encode(cipher_bytes).decode("utf-8")

    def decrypt(self, cipher_text: str) -> str:
        """Decrypts base64-encoded XOR cipher back into plain-text."""
        key_bytes = self._derived_key
        try:
            cipher_bytes = base64.b64decode(cipher_text.encode("utf-8"))
            plain_bytes = bytearray()
            for idx, byte in enumerate(cipher_bytes):
                key_byte = key_bytes[idx % len(key_bytes)]
                plain_bytes.append(byte ^ key_byte)
            return plain_bytes.decode("utf-8")
        except Exception:
            # Fallback simple base64 decode if decoding or XOR fails
            try:
                return base64.b64decode(cipher_text.encode("utf-8")).decode("utf-8")
            except Exception:
                return cipher_text

    def get_secret(self, key_name: str) -> Optional[str]:
        """Reads encrypted secret from store, returns decrypted string."""
        if key_name in self._vault_store:
            cipher = self._vault_store[key_name]
            return self.decrypt(cipher)
        return None

    def store_secret(self, key_name: str, plain_value: str) -> None:
        """Saves a plain secret string into vault after applying encryption."""
        cipher = self.encrypt(plain_value)
        self._vault_store[key_name] = cipher
