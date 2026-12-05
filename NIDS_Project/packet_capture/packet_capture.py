
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from detection_engine.detection_engine import process_packet

from scapy.all import sniff, IP, IPv6, TCP, UDP, ICMP, ICMPv6EchoRequest, ICMPv6EchoReply


CONFIGURATION_PATH = Path(__file__).resolve().parents[1] / "configuration.json"

with CONFIGURATION_PATH.open(encoding="utf-8") as configuration_file:
    CONFIGURATION = json.load(configuration_file)


def packet_to_event(packet, interface):
    """
    Extract useful metadata from a Scapy packet.
    Returns a dictionary or None if the packet isn't supported.
    """

    event = {
        "timestamp": datetime.fromtimestamp(
            float(packet.time), tz=timezone.utc
        ).isoformat(),
        "interface": interface,
        "packet_size": len(packet),
        "src_ip": None,
        "dst_ip": None,
        "protocol": "OTHER",
        "src_port": None,
        "dst_port": None,
        "tcp_flags": None,
        "ttl": None
    }

    # Break packet down by IP version and write to event
    # IPv4
    if IP in packet:
        ip = packet[IP]

        event["src_ip"] = ip.src
        event["dst_ip"] = ip.dst
        event["ttl"] = ip.ttl

    # IPv6
    elif IPv6 in packet:
        ip = packet[IPv6]

        event["src_ip"] = ip.src
        event["dst_ip"] = ip.dst
        event["ttl"] = ip.hlim

    else:
        return None


    # Break packet down by protocol and write to event
    # TCP
    if TCP in packet:
        tcp = packet[TCP]

        event["protocol"] = "TCP"
        event["src_port"] = tcp.sport
        event["dst_port"] = tcp.dport
        event["tcp_flags"] = str(tcp.flags)

    # UDP
    elif UDP in packet:
        udp = packet[UDP]

        event["protocol"] = "UDP"
        event["src_port"] = udp.sport
        event["dst_port"] = udp.dport

    # Identify ICMP and write to event
    # ICMP
    elif ICMP in packet:
        event["protocol"] = "ICMP"
        event["icmp_type"] = packet[ICMP].type
        event["icmp_code"] = packet[ICMP].code

    elif ICMPv6EchoRequest in packet or ICMPv6EchoReply in packet:
        event["protocol"] = "ICMPv6"

    elif IPv6 in packet:
        event["protocol"] = "IPv6"

    else:
        event["protocol"] = "IP"

    return event


def capture_packets(output_file, packet_count=0):
    """
    Capture packets and write normalized events to a JSONL file.

    packet_count=0 means capture indefinitely.
    """

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    configured_interfaces = [
        interface_configuration["name"]
        for interface_configuration in CONFIGURATION["interfaces"]
    ]

    print(f"Capturing packets on: {', '.join(configured_interfaces)}")
    print(f"Writing packet metadata to {output_path}")

    captured_count = 0

    try:
        with open(output_path, "a", encoding="utf-8", buffering=1) as file:

            def process_packet_callback(packet):
                nonlocal captured_count

                event = packet_to_event(
                    packet,
                    getattr(packet, "sniffed_on", interface)
                )

                if event is not None:
                    # Write packet metadata to JSONL
                    file.write(json.dumps(event) + "\n")
                    file.flush()

                    captured_count += 1

                    # Send packet to detection engine
                    process_packet(event)


            sniff(
                iface=configured_interfaces,
                prn=process_packet_callback,
                store=False,
                count=packet_count,
                filter="ip or ip6"
            )

    except KeyboardInterrupt:
        print("\nStopping packet capture...")

    except PermissionError:
        print("\nError: Packet capture requires elevated privileges.")
        raise

    print(f"Capture stopped. Packets recorded: {captured_count}")


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="NIDS Network Packet Capture Service"
    )

    parser.add_argument(
        "-i", "--interface",
        required=True,
        help="Network interface to monitor"
    )

    parser.add_argument(
        "-o", "--output",
        default="data/packets.jsonl",
        help="Output JSONL file"
    )

    parser.add_argument(
        "-c", "--count",
        type=int,
        default=0,
        help="Number of packets to capture (0 = unlimited)"
    )

    args = parser.parse_args()

    capture_packets(
        interface=args.interface,
        output_file=args.output,
        packet_count=args.count
    )
