
import json
from collections import defaultdict, deque
from datetime import datetime
from pathlib import Path
from database.database import insert_alert


CONFIGURATION_PATH = Path(__file__).resolve().parents[1] / "configuration.json"

with CONFIGURATION_PATH.open(encoding="utf-8") as configuration_file:
    CONFIGURATION = json.load(configuration_file)

DETECTION_CONFIGURATION = CONFIGURATION["detection"]

# Initialize dictionaries for tracking packets
port_scan_packet_group = {}
syn_flood_packet_group = defaultdict(deque)
icmp_sweep_packet_group = {}
# dictionary of alerts that are on cooldown
alert_cooldowns = {}

def should_alert(rule, source_ip, timestamp, cooldown_seconds=None):
    if cooldown_seconds is None:
        cooldown_seconds = DETECTION_CONFIGURATION["cooldown_seconds"]

    alert_key = (rule, source_ip)

    last_alert = alert_cooldowns.get(alert_key)

    if last_alert is None or timestamp - last_alert >= cooldown_seconds:
        alert_cooldowns[alert_key] = timestamp
        return True

    return False


def detect_port_scan(packet):
    port_scan_configuration = DETECTION_CONFIGURATION["port_scan"]
    threshold = port_scan_configuration["threshold"]
    window_seconds = port_scan_configuration["window_seconds"]

    if packet.get("protocol") != "TCP":
        return
    
    # Only count TCP SYN packets without ACK
    flags = packet.get("tcp_flags") or ""

    if "S" not in flags or "A" in flags:
        return
    
    source_ip = packet["src_ip"]
    destination_ip = packet["dst_ip"]
    destination_port = packet["dst_port"]

    timestamp = datetime.fromisoformat(
        packet["timestamp"]
    ).timestamp()

    # Track ports separately for each source/destination pair
    connection = (source_ip, destination_ip)

    if connection not in port_scan_packet_group:
        port_scan_packet_group[connection] = {}

    ports = port_scan_packet_group[connection]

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
        if should_alert("port_scan", source_ip, timestamp):
            message = (
                f"Potential port scan detected: "
                f"{source_ip} -> {destination_ip} "
                f"({len(ports)} unique ports)"
            )

            insert_alert({
                "timestamp": packet["timestamp"],
                "rule": "port_scan",
                "severity": "Medium",
                "source_ip": source_ip,
                "destination_ip": destination_ip,
                "message": message,
                "event_count": len(ports),
                "details": {
                    "unique_ports": list(ports.keys()),
                    "threshold": threshold,
                    "window_seconds": window_seconds
                }
            })

            print(message)

    # Remove empty connection entries
    if not ports:
        del port_scan_packet_group[connection]




def detect_syn_flood(packet):
    syn_flood_configuration = DETECTION_CONFIGURATION["syn_flood"]
    threshold = syn_flood_configuration["threshold"]
    window_seconds = syn_flood_configuration["window_seconds"]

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
        if should_alert("syn_flood", source_ip, timestamp):
            message = f"Potential SYN flood detected from {source_ip}"

            insert_alert({
                "timestamp": packet["timestamp"],
                "rule": "syn_flood",
                "severity": "High",
                "source_ip": source_ip,
                "destination_ip": packet["dst_ip"],
                "message": message,
                "event_count": len(timestamps),
                "details": {
                    "threshold": threshold,
                    "window_seconds": window_seconds
                }
            })

    # Remove empty queues to conserve memory
    if not timestamps:
        del syn_flood_packet_group[source_ip]



def detect_icmp_sweep(packet):
    icmp_sweep_configuration = DETECTION_CONFIGURATION["icmp_sweep"]
    threshold = icmp_sweep_configuration["threshold"]
    window_seconds = icmp_sweep_configuration["window_seconds"]

    if packet.get("protocol") != "ICMP":
        return

    # Only count ICMP echo requests (ping requests)
    if packet.get("icmp_type") != 8:
        return

    source_ip = packet["src_ip"]
    destination_ip = packet["dst_ip"]

    timestamp = datetime.fromisoformat(
        packet["timestamp"]
    ).timestamp()

    # Get this source's tracked destination IPs
    if source_ip not in icmp_sweep_packet_group:
        icmp_sweep_packet_group[source_ip] = {}

    destinations = icmp_sweep_packet_group[source_ip]

    # Remove destinations outside the rolling time window
    expired_destinations = [
        ip for ip, ip_timestamp in destinations.items()
        if timestamp - ip_timestamp > window_seconds
    ]

    for ip in expired_destinations:
        del destinations[ip]

    # Update timestamp for this destination
    destinations[destination_ip] = timestamp

    # Check number of unique destinations contacted
    if len(destinations) >= threshold:
        if should_alert("icmp_sweep", source_ip, timestamp):
            message = (
                f"Potential ICMP sweep detected: {source_ip} contacted "
                f"{len(destinations)} unique destinations"
            )

            insert_alert({
                "timestamp": packet["timestamp"],
                "rule": "icmp_sweep",
                "severity": "Medium",
                "source_ip": source_ip,
                "destination_ip": packet["dst_ip"],
                "message": message,
                "event_count": len(destinations),
                "details": {
                    "destinations": list(destinations.keys()),
                    "threshold": threshold,
                    "window_seconds": window_seconds
                }
            })

    # Remove empty source entries
    if not destinations:
        del icmp_sweep_packet_group[source_ip]



def process_packet(packet):
    """Send each packet to our detection functions."""

    detect_port_scan(packet)
    detect_syn_flood(packet)
    detect_icmp_sweep(packet)


