import socket
import time

def query_node(port, cmds):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(2.0)
    s.connect(('127.0.0.1', port))
    s.sendall(b"\r\n\r\n")
    time.sleep(0.5)
    
    # check prompt
    out = ""
    try:
        out = s.recv(2048).decode('latin1', errors='ignore')
    except:
        pass
        
    if "Username:" in out:
        s.sendall(b"admin\r\n")
        time.sleep(0.3)
        s.sendall(b"CiscoSecretP@ss123\r\n")
        time.sleep(0.5)
    elif ">" in out:
        s.sendall(b"enable\r\n")
        time.sleep(0.3)
        s.sendall(b"CiscoSecretP@ss123\r\n")
        time.sleep(0.5)
        
    s.sendall(b"terminal length 0\r\n")
    time.sleep(0.3)
    try:
        s.recv(4096)
    except:
        pass
        
    result = ""
    for c in cmds:
        s.sendall(c.encode('latin1') + b"\r\n")
        time.sleep(0.5)
        while True:
            try:
                chunk = s.recv(4096).decode('latin1', errors='ignore')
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
    res = query_node(5004, [
        "show ip sla summary",
        "show track",
        "show ip bgp 0.0.0.0"
    ])
    print(res)

if __name__ == "__main__":
    main()
