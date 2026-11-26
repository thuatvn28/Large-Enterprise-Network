#!/usr/bin/env python3
"""
verify_ipsla.py — Query live IP SLA, Track, and BGP status on HCMC-EDGE-RTR01.
Credentials are read from environment variables or interactive getpass().
"""

import getpass
import os
import socket
import time


def get_credentials():
    user = os.environ.get("TVI_NET_USER") or input("Enter CLI Username: ").strip()
    password = os.environ.get("TVI_NET_PASS") or getpass.getpass("Enter CLI Password: ")
    secret = os.environ.get("TVI_NET_SECRET") or password
    return user, password, secret


def query_node(port, cmds, creds):
    user, password, secret = creds
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(2.0)
    s.connect(("127.0.0.1", port))
    s.sendall(b"\r\n\r\n")
    time.sleep(0.5)

    out = ""
    try:
        out = s.recv(2048).decode("latin1", errors="ignore")
    except socket.timeout:
        pass

    if "Username:" in out:
        s.sendall(f"{user}\r\n".encode("latin1"))
        time.sleep(0.3)
        s.sendall(f"{password}\r\n".encode("latin1"))
        time.sleep(0.5)
    elif ">" in out:
        s.sendall(b"enable\r\n")
        time.sleep(0.3)
        s.sendall(f"{secret}\r\n".encode("latin1"))
        time.sleep(0.5)

    s.sendall(b"terminal length 0\r\n")
    time.sleep(0.3)
    try:
        s.recv(4096)
    except socket.timeout:
        pass

    result = ""
    for c in cmds:
        s.sendall(c.encode("latin1") + b"\r\n")
        time.sleep(0.5)
        while True:
            try:
                chunk = s.recv(4096).decode("latin1", errors="ignore")
                if not chunk:
                    break
                result += chunk
                if "#" in chunk:
                    break
            except socket.timeout:
                break
    s.close()
    return result


def main():
    print("=== LIVE STATUS CHECK: IP SLA & TRACKING ===")
    creds = get_credentials()
    res = query_node(
        5004,
        [
            "show ip sla summary",
            "show track",
            "show ip bgp 0.0.0.0",
        ],
        creds,
    )
    print(res)


if __name__ == "__main__":
    main()
