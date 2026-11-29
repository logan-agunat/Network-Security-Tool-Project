############################################################
#Author: Logan Agunat
#Date created: 3/17/26
#Date last modified: 11/29/26
#Description: alert_engine.py
############################################################
from collections import defaultdict            # Fix 1: add
from datetime import datetime                  # Fix 2: replace "import datetime"
from scapy.layers.inet import IP, TCP, UDP, ICMP
from scapy.sendrecv import sniff


def check_port_scan(packet, connection_tracker: dict, port_scan_threshold: int) -> None:
    if packet.haslayer(IP) and packet.haslayer(TCP):
        src_ip = packet[IP].src
        dst_port = packet[TCP].dport

        if src_ip not in connection_tracker: # delete
            connection_tracker[src_ip] = () #set to empty set
            connection_tracker[src_ip].append(dst_port)
        ports_scanned = len(connection_tracker[src_ip])
        
        if ports_scanned > port_scan_threshold:
            process_alert(
                "Port Scan detected",
                src_ip,
                f"Scanned: {ports_scanned} ports"
            )
            #reset  for this IP to avoid repeated alerts
            connection_tracker[src_ip] = ()
        
    # # 1. Guard
    # IF packet does NOT have both an IP layer and a TCP layer:
    #     RETURN                      (nothing to check)

    # # 2. Read the fields
    # sender = source IP from the IP layer
    # port   = destination port from the TCP layer

    # # 3. Remember this port for this sender
    # add port to tracker[sender]     (every packet, no "is it new?" check)

    # # 4. Count distinct ports
    # how_many = number of ports in tracker[sender]

    # # 5. Decide
    # IF how_many > threshold:
    #     raise a "Port Scan detected" alert with sender and how_many
    #     empty tracker[sender]       (so it starts counting again)


    

def check_suspicious_ip(packet, black_list):
    if packet.haslayer(IP):
        src_ip = packet[IP].src
        dst_ip = packet[IP].dst
    if src_ip in black_list:
            process_alert("Suspicious IP", src_ip, "source ip is blacklisted..." )
    if dst_ip in black_list:
        process_alert("Suspicious IP", dst_ip, "source ip is blacklisted..." )

    # IF the packet has no IP layer:
    #     stop here (nothing to check)

    # source      = the packet's source IP
    # destination = the packet's destination IP

    # IF source is in the blacklist:
    #     raise an alert saying the SOURCE is blacklisted
    # IF destination is in the blacklist:
    #     raise an alert saying the DESTINATION is blacklisted
   
def check_large_packet(packet, pkt_threshold: int) -> None:

    if packet.haslayer(IP):
        src_ip = packet[IP].src
        pkt_size = len(packet)
        if pkt_size > pkt_threshold:
            process_alert("Large packet detecrted", {src_ip}, 
                          f"Packetsize: {pkt_size} bytes exceed threshold: {pkt_threshold}")

def process_alert(alert_type: str, src_ip: str, details: str) -> None:

    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"ALERT: {alert_type}")
    print(f"ALERT: {alert_type}")
    print(f"Timestamp: {current_time}") 
    print(f"Source: {src_ip}")
    print(f"Details: {details}")
    print("=====================================")

def analyze_packet(packet, black_list: list, pkt_threshold: int, port_scan_threshold: int, connection_tracker: dict) -> None:
    #call check_sus, check large pkt, check port scan
    check_suspicious_ip(packet, black_list)
    check_large_packet(packet, pkt_threshold)
    check_port_scan(packet, connection_tracker, port_scan_threshold)

    # run the blacklist check on the packet
    # run the size check on the packet
    # run the port scan check on the packet

def start_alert_engine(interface: str, count: int) -> None:
    black_list = [] #add malicious ip here later
    pkt_threshold = 1500 #pack threshold
    port_scan_threshold = 10
    connection_tracker = {}
    print(f"Starting alert engine on interface: {interface}")
    print("================================")
    packets = sniff(
        iface = interface,
        count = count,
        prn = lambda packet: analyze_packet(packet, black_list, pkt_threshold, port_scan_threshold, connection_tracker)
    )

    
    # blacklist       = empty SET of bad IPs
    # size_threshold  = a number
    # port_threshold  = 10
    # tracker         = a dictionary where every new key automatically starts as an EMPTY SET

    # print a "starting" message

    # sniff on the interface:
    #     for each packet -> call analyze_packet with the packet and all the settings
    #     count = count
    #     do NOT store packets in memory
    
