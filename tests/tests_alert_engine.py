############################################################
#Author: Logan Agunat
#Date created: 12/1/26
#Date last modified: 12/1/26
#Description: Test file for device.py     
############################################################

from collections import defaultdict
from scapy.layers.inet import IP, TCP
from modules.alert_engine import check_port_scan

def test_many_distinct_ports_trigger_alert(capsys):
    tracker = defaultdict(set)
    for port in range(1,15):
        packet = IP(src="9.9.9.9") / TCP(dport=port)
        check_port_scan(packet, tracker, threshold = 10)
        
    assert "Port Scan detected" in capsys.readouterr().out

def test_same_port_repeatedly_does_not_alert(capsys):
    tracker = defaultdict(set)
    for a in range(50):
        packet = IP(src="1.2.3.4") / TCP(dport=443)
        check_port_scan(packet, tracker, threshold = 10)

    assert "Port Scan detected" not in capsys.readouterr().out


    