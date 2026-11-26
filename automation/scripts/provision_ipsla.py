#!/usr/bin/env python3
"""
provision_ipsla.py — Push IP SLA + Object Tracking + EEM Failover to WAN Edge Routers
Credentials are loaded strictly from environment variables or interactive getpass().
"""

import getpass
import os
import socket
import time

ROUTERS = [
    {
        "name": "HCMC-EDGE-RTR01",
        "port": 5004,
        "ispa_ip": "10.255.1.2",
        "ispa_intf": "GigabitEthernet0/1",
    },
    {
        "name": "HANOI-EDGE-RTR01",
        "port": 5018,
        "ispa_ip": "10.255.2.2",
        "ispa_intf": "GigabitEthernet0/1",
    },
    {
        "name": "DANANG-EDGE-RTR01",
        "port": 5026,
        "ispa_ip": "10.255.3.2",
        "ispa_intf": "GigabitEthernet0/1",
    },
]


def get_credentials():
    user = os.environ.get("TVI_NET_USER") or input("Enter CLI Username: ").strip()
    password = os.environ.get("TVI_NET_PASS") or getpass.getpass("Enter CLI Password: ")
    secret = os.environ.get("TVI_NET_SECRET") or password
    return user, password, secret


def read_until(s, targets, timeout=10.0):
    buf = ""
    start = time.time()
    while time.time() - start < timeout:
        try:
            chunk = s.recv(1024).decode("latin1", errors="ignore")
            if chunk:
                buf += chunk
                for t in targets:
                    if t in buf:
                        return buf
        except socket.timeout:
            pass
        time.sleep(0.1)
    return buf


def provision_router(r, creds):
    user, password, secret = creds
    name = r["name"]
    port = r["port"]
    print(f"[*] Connecting to {name} on port {port}...")
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(2.0)
        s.connect(("127.0.0.1", port))

        s.sendall(b"\r\n\r\n")
        resp = read_until(s, [">", "#", "Password:", "Username:"], timeout=5.0)

        if "Username:" in resp:
            s.sendall(f"{user}\r\n".encode("latin1"))
            read_until(s, ["Password:"], timeout=3.0)
            s.sendall(f"{password}\r\n".encode("latin1"))
            read_until(s, [">", "#"], timeout=3.0)

        if ">" in resp or ">" in read_until(s, [">", "#"], timeout=1.0):
            s.sendall(b"enable\r\n")
            resp2 = read_until(s, ["Password:", "#"], timeout=3.0)
            if "Password:" in resp2:
                s.sendall(f"{secret}\r\n".encode("latin1"))
                read_until(s, ["#"], timeout=3.0)

        s.sendall(b"terminal length 0\r\n")
        time.sleep(0.3)
        s.sendall(b"configure terminal\r\n")
        time.sleep(0.3)

        cmds = [
            "ip sla 1",
            f" icmp-echo {r['ispa_ip']} source-interface {r['ispa_intf']}",
            " threshold 1000",
            " timeout 1000",
            " frequency 3",
            "exit",
            "ip sla schedule 1 life forever start-time now",
            "track 1 ip sla 1 reachability",
            " delay down 6 up 9",
            "event manager applet EEM-ISPA-FAIL",
            " event track 1 state down",
            ' action 1.0 syslog msg "%TVI-WAN-ALERT: ISP-A probe FAILED! Dynamic failover to ISP-B in progress."',
            ' action 2.0 cli command "enable"',
            ' action 2.1 cli command "configure terminal"',
            ' action 2.2 cli command "route-map RM-ISP-A-IN permit 10"',
            ' action 2.3 cli command "set local-preference 50"',
            ' action 2.4 cli command "end"',
            f' action 3.0 cli command "clear ip bgp {r["ispa_ip"]} in"',
            ' action 4.0 syslog msg "%TVI-WAN-ALERT: BGP failover to ISP-B completed."',
            "event manager applet EEM-ISPA-RESTORE",
            " event track 1 state up",
            ' action 1.0 syslog msg "%TVI-WAN-ALERT: ISP-A probe RECOVERED! Preempting back to ISP-A."',
            ' action 2.0 cli command "enable"',
            ' action 2.1 cli command "configure terminal"',
            ' action 2.2 cli command "route-map RM-ISP-A-IN permit 10"',
            ' action 2.3 cli command "set local-preference 150"',
            ' action 2.4 cli command "end"',
            f' action 3.0 cli command "clear ip bgp {r["ispa_ip"]} in"',
            ' action 4.0 syslog msg "%TVI-WAN-ALERT: Primary ISP-A restored successfully."',
            "end",
            "write memory",
        ]

        for c in cmds:
            s.sendall(c.encode("latin1") + b"\r\n")
            time.sleep(0.15)

        time.sleep(2.0)
        read_until(s, ["[OK]", "#"], timeout=5.0)
        s.close()
        print(f"[+] Successfully configured {name}")
        return True
    except Exception as e:
        print(f"[-] Failed {name}: {e}")
        return False


def main():
    print("=== PROVISIONING ADVANCED IP SLA TRACKING ===")
    creds = get_credentials()
    for r in ROUTERS:
        provision_router(r, creds)


if __name__ == "__main__":
    main()
