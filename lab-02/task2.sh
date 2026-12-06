#!/bin/bash

PCAP_FILE="capture-8-2.pcap"

# Find the infected malware signature ja4
ja4_infected=$(
    tshark -r $PCAP_FILE \
        -Y 'tls.handshake.extensions_server_name contains "syncbridge.example"' \
        -T fields \
        -e tls.handshake.ja4
)

# Infected PC's server names connections 
# | strip the useless part | merge them together
flag=$(tshark -r $PCAP_FILE \
    -Y 'tls.handshake.ja4 == '${ja4_infected}'' \
    -T fields \
    -e tls.handshake.extensions_server_name \
     | cut -d '.' -f1 | paste -sd '')

# Print the resulting flag to the screen
echo "netsec{$flag}"
