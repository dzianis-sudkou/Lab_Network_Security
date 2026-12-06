#!/bin/bash

PCAP_FILE="capture-8-2.pcap"

tshark -r $PCAP_FILE \
    -Y 'wlan.sa == a4:83:e7:06:57:69' \
    -T fields \
    -e frame.number \
    -e wlan.ccmp.extiv \
    -e frame.len \
    -e data.data \
    -e wlan.sa \
    -e _ws.col.protocol \
    -e eapol.keydes.replay_counter \
    -e _ws.col.info \
    -e wlan.fc.retry \
    -E header=y -E separator=, -E quote=d >task2.csv
