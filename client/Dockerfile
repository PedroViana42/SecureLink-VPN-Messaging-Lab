FROM python:3.9-slim

RUN apt-get update && apt-get install -y \
    openvpn \
    iproute2 \
    procps \
    && rm -rf /var/lib/apt/lists/*

# Install python dependencies
COPY app/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

WORKDIR /app
COPY app/ .

WORKDIR /etc/openvpn
COPY client/client_entrypoint.sh .
RUN chmod +x client_entrypoint.sh

# Use environment variable CLIENT_NAME to distinguish between filiais
ENTRYPOINT ["./client_entrypoint.sh"]
