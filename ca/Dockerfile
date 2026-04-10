FROM debian:bullseye-slim

RUN apt-get update && apt-get install -y \
    openssl \
    bash \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /ca
COPY . .

RUN chmod +x init_ca.sh

# The script handles everything and then the container exits
CMD ["./init_ca.sh"]
