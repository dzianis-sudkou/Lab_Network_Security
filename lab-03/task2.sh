#!/bin/bash

tshark -r "${1:-}" --color \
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
