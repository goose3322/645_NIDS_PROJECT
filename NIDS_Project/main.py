
import argparse

from packet_capture.packet_capture import capture_packets


def main():
    parser = argparse.ArgumentParser(
        description="CS 645 Network Intrusion Detection System"
    )

    parser.add_argument(
        "-i", "--interface", 
        required=True,
        help="Network interface to monitor"
    )

    parser.add_argument(
        "-o", "--output",
        default="data/packets.jsonl",
        help="Packet log output file"
    )

    parser.add_argument(
        "-c", "--count",
        type=int,
        default=0,
        help="Number of packets to capture (0 = unlimited)"
    )

    args = parser.parse_args()

    print("================================")
    print(" Network Intrusion Detection")
    print("================================")

    capture_packets(
        interface=args.interface,
        output_file=args.output,
        packet_count=args.count
    )


if __name__ == "__main__":
    main()
