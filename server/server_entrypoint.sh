#!/bin/bash
set -e

# Ensure the log file exists
touch /etc/openvpn/openvpn.log

echo "[*] Starting OpenVPN Server..."
openvpn --config /etc/openvpn/server.conf --daemon --log /etc/openvpn/openvpn.log

# Wait for tun0 interface
echo "[*] Waiting for tun0 interface..."
MAX_RETRIES=10
COUNT=0
while ! ip addr show tun0 > /dev/null 2>&1; do
    sleep 1
    COUNT=$((COUNT + 1))
    if [ $COUNT -ge $MAX_RETRIES ]; then
        echo "[!] Error: tun0 interface not found after $MAX_RETRIES seconds."
        cat /etc/openvpn/openvpn.log
        exit 1
    fi
done

echo "[*] tun0 is up. Starting Secure Messaging Server..."
# Run the messaging server in the foreground
python3 /app/message_server.py
