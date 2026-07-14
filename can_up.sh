#!/bin/bash
# Bring up the two CAN interfaces that udev has already given stable names
BITRATE=1000000

for iface in can_master can_follower; do
    if ! ip link show "$iface" &>/dev/null; then
        echo "Error: $iface not found. Check USB connection and udev rules."
        exit 1
    fi
    sudo ip link set "$iface" down 2>/dev/null
    sudo ip link set "$iface" type can bitrate $BITRATE
    sudo ip link set "$iface" up
    echo "$iface activated at ${BITRATE} bps"
done
