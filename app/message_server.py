# app/message_server.py
import socket
import binascii
from crypto import ecdh, kdf, chacha20

def start_server(host='0.0.0.0', port=5000):
    print(f"[*] Secure Messaging Server listening on {host}:{port}")
    
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((host, port))
    server_socket.listen(1)
    
    conn, addr = server_socket.accept()
    print(f"[+] Connection established from {addr}")
    
    try:
        # Phase 1: Key Generation (Ephemeral)
        print("\n--- Phase 1: Key Generation ---")
        priv_key, pub_key = ecdh.generate_key_pair()
        pub_bytes = ecdh.serialize_public_key(pub_key)
        print(f"[v] Server Public Key generated.")
        
        # Phase 2: Handshake (Exchange Keys)
        print("\n--- Phase 2: Handshake (Key Exchange) ---")
        # Step A: Send Server Public Key
        # Prepend length for stability
        conn.sendall(len(pub_bytes).to_bytes(4, byteorder='big'))
        conn.sendall(pub_bytes)
        print("[>] Server Public Key sent to client.")
        
        # Step B: Receive Client Public Key
        data_len = int.from_bytes(conn.recv(4), byteorder='big')
        peer_pub_bytes = conn.recv(data_len)
        peer_pub_key = ecdh.deserialize_public_key(peer_pub_bytes)
        print(f"[<] Client Public Key received: {binascii.hexlify(peer_pub_bytes)[:64]}...")
        
        # Phase 3: Key Derivation
        print("\n--- Phase 3: Key Derivation (ECDH + HKDF) ---")
        shared_secret = ecdh.compute_shared_secret(priv_key, peer_pub_key)
        derived_key = kdf.derive_key(shared_secret, info=b"SecureLink_App_Key")
        print(f"[v] Symmetric Key derived: {binascii.hexlify(derived_key).decode()}")
        
        # Phase 4: Receive Encrypted Message
        print("\n--- Phase 4: Receiving Encrypted Message ---")
        nonce = conn.recv(12)
        ciphertext = conn.recv(1024) # Expecting the rest of the message
        
        print(f"[<] Nonce received: {binascii.hexlify(nonce).decode()}")
        print(f"[<] Ciphertext (with tag) received: {binascii.hexlify(ciphertext).decode()}")
        
        tag = chacha20.get_tag(ciphertext)
        print(f"[v] Poly1305 Tag extracted: {binascii.hexlify(tag).decode()}")
        
        # Phase 5: Decipher and Verify
        print("\n--- Phase 5: Decipher and Verify ---")
        plaintext = chacha20.decrypt(derived_key, nonce, ciphertext)
        print(f"[+] VERIFIED MESSAGE: {plaintext.decode()}")
        
    finally:
        conn.close()
        server_socket.close()

if __name__ == "__main__":
    start_server()
