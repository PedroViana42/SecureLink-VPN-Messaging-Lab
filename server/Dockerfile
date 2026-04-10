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

# Server config and entrypoint
WORKDIR /etc/openvpn
COPY server/server.conf .
COPY server/server_entrypoint.sh .
RUN chmod +x server_entrypoint.sh

ENTRYPOINT ["./server_entrypoint.sh"]
