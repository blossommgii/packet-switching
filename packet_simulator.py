import random
import matplotlib.pyplot as plt

def simulate_packet_switching(message_size, packet_size, loss_prob, min_delay=0.01, max_delay=0.1, timeout=0.15, seed=42):
    """
    Simulates splitting a message into numbered packets, transmitting them
    over an unreliable channel with random delays/losses, and reassembling in order.
    """
    rng = random.Random(seed)
    
    # 1. Split message into numbered packets (0 to N-1)
    num_packets = (message_size + packet_size - 1) // packet_size
    packets_to_send = list(range(num_packets))
    
    received_packets = {}  # seq_num -> arrival_time
    retransmissions = 0
    current_time = 0.0
    
    # 2. Transmit and retransmit lost packets until all are received
    while len(received_packets) < num_packets:
        round_max_time = current_time
        
        for seq in packets_to_send:
            # Check if packet is dropped based on loss probability
            if rng.random() < loss_prob:
                # Packet lost: sender waits until timeout before retransmitting
                round_max_time = max(round_max_time, current_time + timeout)
            else:
                # Packet arrives with a random propagation/queuing delay
                delay = rng.uniform(min_delay, max_delay)
                arrival_time = current_time + delay
                received_packets[seq] = arrival_time
                round_max_time = max(round_max_time, arrival_time)
        
        # Identify missing packets for retransmission
        packets_to_send = [seq for seq in range(num_packets) if seq not in received_packets]
        if packets_to_send:
            retransmissions += len(packets_to_send)
            current_time = round_max_time

    # 3. Reassemble in order (verified by sorting sequence numbers)
    reassembled_order = sorted(received_packets.keys())
    assert reassembled_order == list(range(num_packets)), "Reassembly failed!"
    
    total_delivery_time = max(received_packets.values())
    return total_delivery_time, retransmissions, num_packets


if __name__ == "__main__":
    # --- HAND-CHECKED TEST ---
    # 1000-byte message in 100-byte packets = 10 packets
    test_time, test_retx, test_count = simulate_packet_switching(
        message_size=1000, packet_size=100, loss_prob=0.2, seed=42
    )
    print(f"Hand-Checked Test -> Total Packets: {test_count} | Delivery Time: {test_time:.4f}s | Retransmissions: {test_retx}")

    # --- PLOT: DELIVERY TIME VS. LOSS PROBABILITY + STRETCH (SMALL VS. LARGE PACKETS) ---
    loss_probabilities = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7]
    message_bytes = 1000
    trials = 50  # Average over 50 seeds for a smooth, reliable curve

    packet_sizes = {
        "Small Packets (50B -> 20 pkts)": 50,
        "Standard Packets (100B -> 10 pkts)": 100,
        "Large Packets (250B -> 4 pkts)": 250
    }

    plt.figure(figsize=(8, 5))

    for label, pkt_size in packet_sizes.items():
        avg_times = []
        for p in loss_probabilities:
            times = [
                simulate_packet_switching(message_bytes, pkt_size, p, seed=s)[0]
                for s in range(trials)
            ]
            avg_times.append(sum(times) / trials)
        plt.plot(loss_probabilities, avg_times, marker='o', label=label)

    plt.title("Packet Switching: Total Delivery Time vs. Loss Probability")
    plt.xlabel("Packet Loss Probability")
    plt.ylabel("Average Delivery Time (seconds)")
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.savefig("delivery_vs_loss.png", dpi=300)
    plt.show()
