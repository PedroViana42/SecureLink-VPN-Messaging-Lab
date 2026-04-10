# app/message_client.py
import socket
import binascii
import sys
import os
from crypto import ecdh, kdf, chacha20

def start_client(host='10.8.0.1', port=5000, message="Mensagem Ultra Secreta da Filial!"):
    print(f"[*] Connecting to Secure Messaging Server at {host}:{port}")
    
    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.settimeout(30) # Wait for VPN to stabilize
        client_socket.connect((host, port))
        print("[+] Connected.")
        
        # Phase 1: Key Generation (Ephemeral)
        print("\n--- Phase 1: Key Generation ---")
        priv_key, pub_key = ecdh.generate_key_pair()
        pub_bytes = ecdh.serialize_public_key(pub_key)
        print(f"[v] Client Public Key generated.")
        
        # Phase 2: Handshake (Key Exchange)
        print("\n--- Phase 2: Handshake (Key Exchange) ---")
        # Step A: Receive Server Public Key
        data_len = int.from_bytes(client_socket.recv(4), byteorder='big')
        peer_pub_bytes = client_socket.recv(data_len)
        peer_pub_key = ecdh.deserialize_public_key(peer_pub_bytes)
        print(f"[<] Server Public Key received: {binascii.hexlify(peer_pub_bytes)[:64]}...")
        
        # Step B: Send Client Public Key
        client_socket.sendall(len(pub_bytes).to_bytes(4, byteorder='big'))
        client_socket.sendall(pub_bytes)
        print("[>] Client Public Key sent back to server.")
        
        # Phase 3: Key Derivation
        print("\n--- Phase 3: Key Derivation (ECDH + HKDF) ---")
        shared_secret = ecdh.compute_shared_secret(priv_key, peer_pub_key)
        derived_key = kdf.derive_key(shared_secret, info=b"SecureLink_App_Key")
        print(f"[v] Symmetric Key derived: {binascii.hexlify(derived_key).decode()}")
        
        # Phase 4: Encrypt and Send
        print("\n--- Phase 4: Encrypt and Send Message ---")
        plaintext = message.encode()
        nonce, ciphertext = chacha20.encrypt(derived_key, plaintext)
        
        print(f"[>] Plaintext: {message}")
        print(f"[>] Nonce generated: {binascii.hexlify(nonce).decode()}")
        print(f"[>] Ciphertext (with tag): {binascii.hexlify(ciphertext).decode()}")
        
        tag = chacha20.get_tag(ciphertext)
        print(f"[v] Poly1305 Tag included: {binascii.hexlify(tag).decode()}")
        
        # Send nonce and ciphertext
        client_socket.sendall(nonce)
        client_socket.sendall(ciphertext)
        print("\n[+] Message sent successfully.")
        
    except (ConnectionRefusedError, socket.timeout):
        print(f"[!] ERROR: Could not connect to the server at {host}:5000. Make sure the VPN tunnel is established and the server is listening.")
    finally:
        client_socket.close()

if __name__ == "__main__":
    target_host = os.getenv("MSG_SERVER_HOST", "10.8.0.1")
    msg = sys.argv[1] if len(sys.argv) > 1 else "Mensagem Ultra Secreta da Filial!"
    start_client(host=target_host, message=msg)
