#!/bin/bash
set -e

# Config
OVPN_FILE="/etc/openvpn/shared/${CLIENT_NAME}.ovpn"
LOG_FILE="/etc/openvpn/openvpn.log"

echo "[*] Starting VPN Client for ${CLIENT_NAME}..."

if [ ! -f "$OVPN_FILE" ]; then
    echo "[!] Error: Config file $OVPN_FILE not found."
    exit 1
fi

# Start OpenVPN in background
openvpn --config "$OVPN_FILE" --daemon --log "$LOG_FILE"

# Wait for tun0
echo "[*] Waiting for tun0 interface..."
MAX_RETRIES=15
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

echo "[*] tun0 is up. Sending Secure Message to Server..."
# Run the messaging client
# Host is 'vpn-server' (the service name in docker-compose)
python3 /app/message_client.py "Mensagem da $CLIENT_NAME enviada com seguranca!"
