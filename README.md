# chrome-dpapi-decrypt

Offline Chrome password recovery via DPAPI. Full chain from Chrome artefacts + user password → clear-text saved passwords. This is one of the more useful DFIR processes I keep coming back to.

The idea :
Chrome encrypts saved passwords with a key that is itself protected by Windows DPAPI. If you have the user’s password (or can recover it) and the Protect folder, you can unwrap the entire chain offline.

The method :

1. Decrypt the DPAPI Master Key

```bash
impacket-dpapi masterkey \
  -file <GUID-file> \
  -sid S-1-5-21-...-1000 \
  -password <user-password>
```

You get a long hex string — the decrypted master key.

2. Unwrap Chrome’s AES key

Chrome stores it in `Local State` under `os_crypt.encrypted_key` (Base64). Decode it, strip the first 5 bytes (`DPAPI` marker), and save the remaining blob.

```bash
impacket-dpapi unprotect \
  -file chrome_key.blob \
  -key 0x<master-key-hex>
```

Now you have the 32-byte AES key Chrome uses for modern password blobs.

3. Decrypt the v10 password

Chrome’s current format:
- First 3 bytes: `v10`
- Next 12 bytes: nonce
- Rest: ciphertext + 16-byte GCM tag

Feed the AES key + blob into AES-256-GCM. There’s a small helper script in this repo for the final step.

Things worth knowing :
- The master key is bound to the specific SID + password. You need both.
- The `Preferred` file in the Protect folder just points to the current master key GUID.
- This process stops at clear-text passwords. Encrypted containers are a separate problem.
- Works on modern Chrome/Edge (v10 / AES-GCM). Older pure-DPAPI blobs use a different path.

Files :
- `recover_v10.py` — decrypts a v10 blob once you already have the AES key
