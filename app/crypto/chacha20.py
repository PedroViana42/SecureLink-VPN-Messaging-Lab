# app/crypto/chacha20.py
import os
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
from cryptography.exceptions import InvalidTag

def encrypt(key, plaintext, associated_data=None):
    """
    Encrypts plaintext using ChaCha20-Poly1305 AEAD.
    
    Args:
        key (bytes): 32-byte symmetric key.
        plaintext (bytes): The data to encrypt.
        associated_data (bytes): Optional authenticated (but not encrypted) data.
        
    Returns:
        tuple: (nonce, ciphertext_with_tag)
    """
    nonce = os.urandom(12)  # Standard nonce size for ChaCha20Poly1305
    chacha = ChaCha20Poly1305(key)
    ciphertext = chacha.encrypt(nonce, plaintext, associated_data)
    
    # In ChaCha20Poly1305 implementation, the tag is usually appended to the ciphertext
    # We'll return the full ciphertext (which includes the tag) and the nonce.
    return nonce, ciphertext

def decrypt(key, nonce, ciphertext, associated_data=None):
    """
    Decrypts and verifies ciphertext using ChaCha20-Poly1305 AEAD.
    
    Args:
        key (bytes): 32-byte symmetric key.
        nonce (bytes): The 12-byte nonce used during encryption.
        ciphertext (bytes): The ciphertext (including the tag).
        associated_data (bytes): The same associated data used during encryption.
        
    Returns:
        bytes: The decrypted plaintext.
        
    Raises:
        InvalidTag: If authentication failed.
    """
    chacha = ChaCha20Poly1305(key)
    try:
        plaintext = chacha.decrypt(nonce, ciphertext, associated_data)
        return plaintext
    except InvalidTag:
        print("[!] ERROR: Authentication failed (Invalid Tag). The data or key is incorrect.")
        raise

def get_tag(ciphertext):
    """Extracts the 16-byte Poly1305 tag from the encrypted data for display."""
    return ciphertext[-16:]
