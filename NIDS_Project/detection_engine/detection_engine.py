
import json
from multiprocessing import Queue
from collections import defaultdict, deque
from datetime import datetime

# Initialize dictionaries for tracking packets
port_scan_packet_group = defaultdict(dict)
syn_flood_packet_group = defaultdict(deque)


def detect_port_scan(packet):
    # TODO: Read threshold values from configuration file
    threshold = 20
    window_seconds = 10

    if packet.get("protocol") != "TCP":
        return

    source_ip = packet["src_ip"]
    destination_ip = packet["dst_ip"]
    destination_port = packet["dst_port"]

    timestamp = datetime.fromisoformat(
        packet["timestamp"]
    ).timestamp()

    # Get this source's tracked destination ports
    ports = port_scan_packet_group[source_ip]

    # Remove ports outside the rolling time window
    expired_ports = [
        port for port, port_timestamp in ports.items()
        if timestamp - port_timestamp > window_seconds
    ]

    for port in expired_ports:
        del ports[port]

    # Update the timestamp for this destination port
    ports[destination_port] = timestamp

    # Check the number of unique ports contacted
    if len(ports) >= threshold:
        print(f"Potential port scan detected from {source_ip}")

    # Remove empty source entries
    if not ports:
        del port_scan_packet_group[source_ip]



def detect_syn_flood(packet):
    # TODO: Read threshold values from configuration file
    threshold = 100
    window_seconds = 5

    # Check if packet is a TCP SYN (but not SYN-ACK)
    flags = packet.get("tcp_flags") or ""
    if "S" not in flags or "A" in flags:
        return

    source_ip = packet["src_ip"]

    # Convert ISO timestamp into seconds
    timestamp = datetime.fromisoformat(
        packet["timestamp"]
    ).timestamp()

    # Get this source's timestamp queue
    timestamps = syn_flood_packet_group[source_ip]

    # Add the new packet's timestamp
    timestamps.append(timestamp)

    # Remove timestamps outside the rolling time window, 
    # calculates difference between current timestamp and the oldest timestamp in the queue, 
    # if difference is greater than window_seconds, remove the oldest timestamp
    while timestamps and timestamp - timestamps[0] > window_seconds:
        timestamps.popleft()

    # Check how many SYN packets this source sent within the window
    if len(timestamps) >= threshold:
        # TODO: write alert
        print(f"Potential SYN flood detected from {source_ip}")

    # Remove empty queues to conserve memory
    if not timestamps:
        del syn_flood_packet_group[source_ip]


def detect_icmp_sweep(packet):
    # ICMP sweep detection logic goes here
    pass


def process_packet(packet):
    """Send each packet to our detection functions."""

    detect_port_scan(packet)
    detect_syn_flood(packet)
    detect_icmp_sweep(packet)


def run_detection_engine(packet_queue):
    """Continuously receive packets from the capture process."""

    print("Detection engine started...")

    while True:
        packet = packet_queue.get()

        process_packet(packet)


if __name__ == "__main__":
    packet_queue = Queue()
    run_detection_engine(packet_queue)
