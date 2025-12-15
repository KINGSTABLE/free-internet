import socket
import threading
import struct
import select

# Config – change these for your credentials
USERNAME = b"proxyuser"
PASSWORD = b"proxypass123"

SOCKS_VERSION = 5
AUTH_REQUIRED = True  # Set to False for no auth (less secure)

def handle_client(client_sock):
    try:
        # Greeting
        version, nmethods = client_sock.recv(2)
        if version != SOCKS_VERSION:
            client_sock.close()
            return
        methods = client_sock.recv(nmethods)
        
        auth_method = 2 if AUTH_REQUIRED and 2 in methods else 0
        client_sock.sendall(bytes([SOCKS_VERSION, auth_method]))
        
        if auth_method == 2:
            # Username/Password auth
            version = client_sock.recv(1)[0]
            ulen = client_sock.recv(1)[0]
            uname = client_sock.recv(ulen)
            plen = client_sock.recv(1)[0]
            pword = client_sock.recv(plen)
            if uname == USERNAME and pword == PASSWORD:
                client_sock.sendall(b"\x01\x00")  # Success
            else:
                client_sock.sendall(b"\x01\x01")  # Fail
                client_sock.close()
                return
        
        # Request
        version, cmd, _, atyp = client_sock.recv(4)
        if version != SOCKS_VERSION or cmd != 1:  # Only CONNECT supported
            client_sock.close()
            return
        
        if atyp == 1:  # IPv4
            dest_addr = socket.inet_ntoa(client_sock.recv(4))
        elif atyp == 3:  # Domain
            len_ = client_sock.recv(1)[0]
            dest_addr = client_sock.recv(len_).decode()
        elif atyp == 4:  # IPv6 – basic support
            dest_addr = socket.inet_ntop(socket.AF_INET6, client_sock.recv(16))
        else:
            client_sock.close()
            return
        
        dest_port = struct.unpack(">H", client_sock.recv(2))[0]
        
        # Connect to destination
        try:
            remote_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            remote_sock.connect((dest_addr, dest_port))
            bind_addr, bind_port = remote_sock.getsockname()[:2]
        except Exception:
            client_sock.sendall(bytes([SOCKS_VERSION, 5, 0, 1, 0, 0, 0, 0, 0, 0]))  # Fail
            client_sock.close()
            return
        
        # Success reply
        reply = bytes([SOCKS_VERSION, 0, 0, 1]) + socket.inet_aton(bind_addr) + struct.pack(">H", bind_port)
        client_sock.sendall(reply)
        
        # Forward data
        while True:
            r, _, _ = select.select([client_sock, remote_sock], [], [])
            if client_sock in r:
                data = client_sock.recv(4096)
                if not data:
                    break
                remote_sock.sendall(data)
            if remote_sock in r:
                data = remote_sock.recv(4096)
                if not data:
                    break
                client_sock.sendall(data)
    except Exception:
        pass
    finally:
        client_sock.close()
        if 'remote_sock' in locals():
            remote_sock.close()

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(('0.0.0.0', 1080))
    server.listen(100)
    print("SOCKS5 proxy running on port 1080")
    
    while True:
        client, addr = server.accept()
        threading.Thread(target=handle_client, args=(client,)).start()

if __name__ == '__main__':
    main()
  
