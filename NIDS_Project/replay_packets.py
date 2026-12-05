import json

from detection_engine.detection_engine import (
    detect_syn_flood,
    detect_port_scan
)

def replay_packets():
    with open("packet_capture/data/packets.jsonl", "r") as file:
        for line in file:
            packet = json.loads(line)

            detect_syn_flood(packet)
            detect_port_scan(packet)


if __name__ == "__main__":
    replay_packets()