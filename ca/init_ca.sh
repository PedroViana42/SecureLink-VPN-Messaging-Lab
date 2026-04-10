#!/bin/bash
# init_ca.sh
set -e

# Config
CA_DB="./ca_db"
SHARED_VOLUME="../shared_volume"
CN_CA="SecureLink Root CA"
ORG="SecureLink Ltda"
LOCATION="/C=BR/ST=SP/L=Sao Paulo/O=$ORG"

# 1. Initialize CA structure
echo "Cleaning up previous CA database to ensure a fresh start..."
rm -rf $CA_DB
mkdir -p $CA_DB/{certs,crl,newcerts,private}
chmod 700 $CA_DB/private
touch $CA_DB/index.txt
echo 1000 > $CA_DB/serial

# 2. Generate CA Key and Certificate
echo "Generating CA key (P-256)..."
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:prime256v1 -out $CA_DB/private/ca.key

echo "Creating Root CA Certificate..."
openssl req -config openssl.cnf -key $CA_DB/private/ca.key \
    -new -x509 -days 3650 -sha256 -extensions v3_ca \
    -subj "$LOCATION/CN=$CN_CA" \
    -out $CA_DB/certs/ca.crt

# 3. Helper function to generate and sign certificates
generate_cert() {
    local name=$1
    local common_name=$2
    local extension=$3

    echo "--- Generating certificate for: $name ($common_name) ---"
    openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:prime256v1 -out $CA_DB/private/$name.key
    openssl req -config openssl.cnf -new -sha256 -key $CA_DB/private/$name.key \
        -subj "$LOCATION/CN=$common_name" -out $CA_DB/certs/$name.csr
    openssl ca -config openssl.cnf -batch -notext -md sha256 -extensions "$extension" \
        -in $CA_DB/certs/$name.csr -out $CA_DB/certs/$name.crt
}

# 4. Helper function to generate .ovpn for clients
generate_ovpn() {
    local name=$1
    local vpn_server="vpn-server"
    
    echo "Creating .ovpn client config for $name..."
    cat > $CA_DB/certs/$name.ovpn <<EOF
client
dev tun
proto udp
remote $vpn_server 1194
resolv-retry infinite
nobind
persist-key
persist-tun
remote-cert-tls server
data-ciphers CHACHA20-POLY1305
tls-version-min 1.3
verb 3

<ca>
$(cat $CA_DB/certs/ca.crt)
</ca>
<cert>
$(cat $CA_DB/certs/$name.crt)
</cert>
<key>
$(cat $CA_DB/private/$name.key)
</key>
EOF
}

# 5. Generate Server and Branch certificates
generate_cert "server" "vpn.securelink.com" "server_cert"
generate_cert "filial_norte" "Filial Norte" "client_cert"
generate_cert "filial_sul" "Filial Sul" "client_cert"

# 6. Generate Client Configs
generate_ovpn "filial_norte"
generate_ovpn "filial_sul"

# 7. Distribution to Shared Volume
echo "Distributing to $SHARED_VOLUME..."
mkdir -p $SHARED_VOLUME
cp $CA_DB/certs/ca.crt $SHARED_VOLUME/
cp $CA_DB/certs/server.crt $SHARED_VOLUME/
cp $CA_DB/private/server.key $SHARED_VOLUME/
cp $CA_DB/certs/filial_norte.ovpn $SHARED_VOLUME/
cp $CA_DB/certs/filial_sul.ovpn $SHARED_VOLUME/

echo "CA Setup Complete!"
