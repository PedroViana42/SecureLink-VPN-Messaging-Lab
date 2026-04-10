# app/crypto/ecdh.py
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization

def generate_key_pair():
    """Generates an ephemeral P-256 private/public key pair."""
    private_key = ec.generate_private_key(ec.SECP256R1())
    public_key = private_key.public_key()
    return private_key, public_key

def serialize_public_key(public_key):
    """Serializes the public key to SubjectPublicKeyInfo bytes."""
    return public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

def deserialize_public_key(data):
    """Deserializes SubjectPublicKeyInfo bytes back into a public key object."""
    return serialization.load_pem_public_key(data)

def compute_shared_secret(private_key, peer_public_key):
    """Computes the raw shared secret using ECDH."""
    return private_key.exchange(ec.ECDH(), peer_public_key)
