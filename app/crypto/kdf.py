# app/crypto/kdf.py
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes

def derive_key(shared_secret, info=b"", salt=None, length=32):
    """
    Derives a symmetric key from a shared secret using HKDF-SHA256.
    
    Args:
        shared_secret (bytes): The raw shared secret from ECDH.
        info (bytes): Context-specific info string (configurable).
        salt (bytes): Optional salt for the KDF.
        length (int): Desired length of the derived key in bytes.
        
    Returns:
        bytes: The derived symmetric key.
    """
    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=length,
        salt=salt,
        info=info,
    )
    return hkdf.derive(shared_secret)
