#!/bin/bash

# # Wireshark analysis
#
# Devices:
# [Tile, ENV-Kitchen, Mi Scale, ENV-MeetingRoom]
# {
#   "Tile" : f9:8c:3e:12:73:25,
#   "ENV-Kitchen" : 58:2d:34:4a:4d:f2,
#   "Tile 2" : cd:47:e3:63:33:b6
#   "Mi Scale" :  cd:de:33:6f:34:84,
#   "ENV-MeetingRoom" : a4:c1:38:78:a5:0a,
# }

PCAP_FILE="capture-8.pcap"

# Find the advertising address of the ENV-MeetingRoom device
env_meeting_room=$(tshark -r $PCAP_FILE \
    -Y 'btcommon.eir_ad.entry.device_name == "ENV-MeetingRoom"' \
    -T fields \
    -e btle.advertising_address | head --lines=1)

echo "Env Meeting Room device address is $env_meeting_room.\n"

# Find the new access address proposed by device
access_address=$(tshark -r $PCAP_FILE \
    -Y "btle.advertising_address == $env_meeting_room" \
    -T fields \
    -e btle.link_layer_data.access_address | sed '/^$/d' | head --lines 1)

echo "Access address of the conversation is $access_address.\n"

# Extract values from the conversation
# sort them, remove duplicates, cut the first part (5 bytes),
# and transform it from hex to bytes
tshark -r $PCAP_FILE \
    -Y "btle.access_address == $access_address" \
    -Y "_ws.col.protocol == ATT" \
    -Y "btatt.opcode == 0x1b" \
    -Y "btatt.handle == 0x0030" \
    -T fields \
    -e btatt.value | sort | uniq | cut --bytes=5- | xxd -r -p
