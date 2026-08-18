#!/usr/bin/env python3
"""
Decrypt a Chrome v10 (AES-256-GCM) password blob once you already have
the 32-byte AES key recovered via DPAPI.
"""

import sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def decrypt_v10(aes_key: bytes, blob: bytes) -> bytes:
    if not blob.startswith(b"v10"):
        raise ValueError("Not a v10 blob")

    nonce = blob[3:15]
    ciphertext_and_tag = blob[15:]

    aesgcm = AESGCM(aes_key)
    return aesgcm.decrypt(nonce, ciphertext_and_tag, None)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <aes_key_hex> <password_blob_hex>")
        sys.exit(1)

    key = bytes.fromhex(sys.argv[1])
    blob = bytes.fromhex(sys.argv[2])

    try:
        password = decrypt_v10(key, blob)
        print(password.decode("utf-8", errors="replace"))
    except Exception as e:
        print(f"[-] Decryption failed: {e}")
        sys.exit(1)
