#!/bin/bash

PCAP_FILE="capture-8-2.pcap"

# Print the opcode, handle, 
# access_address and value fields 
tshark -r $PCAP_FILE \
    -Y "btatt" \
    -T fields \
    -e btatt.opcode \
    -e btatt.handle \
    -e btle.access_address \
    -e btatt.value
