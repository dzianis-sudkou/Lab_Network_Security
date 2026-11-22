#!/bin/bash

# in case the command fails
set -euo pipefail

PCAP_FILE="${1:-}"

if [[ -z "$PCAP_FILE" || ! -f "$PCAP_FILE" ]]; then
    echo "Usage: $0 <path_to_pcap"
    exit 1
fi

echo "Extract hashes from the PCAP dump"
hcxpcapngtool $PCAP_FILE -o task1-acme.txt

echo "Start the bruteforce using hashcat"

# Use hashcat with the CPU mode enabled and mask to brute-force the extracted hashes
hashcat -D 1 -m 22000 -a 3 task1-acme.txt 'Acme?d?d?d?d?d?d' -o task1-decrypted.txt

# Print to the console
cat task1-decrypted.txt
