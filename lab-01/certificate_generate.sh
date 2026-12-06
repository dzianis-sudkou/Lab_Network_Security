#!/bin/bash

# Generate openssl certificate
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout key.pem \
    -out cert.pem \
    -subj "/CN=netsec.lab" \
    -addext "subjectAltName = DNS:server.netsec.lab"
