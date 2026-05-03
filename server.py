import selectors
import socket
import ssl
import sys
from typing import Optional
import threading
import uuid

selector = selectors.DefaultSelector()

SERVER_ADDR = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
SERVER_PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 5000

# TLS
KEY_PATH = "./certs/server.key"
CERT_PATH = "./certs/server.crt"

context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
context.load_cert_chain(CERT_PATH, KEY_PATH)

clients = {}  # id -> socket
clients_lock = threading.Lock()


def add_client(sock):
    with clients_lock:
        while True:
            client_id = str(uuid.uuid4())[:8]
            if client_id not in clients:
                clients[sock] = client_id
                return


def list_clients():
    if not clients:
        return "[*] No clients available"
    with clients_lock:
        result = []
        for cid, sock in clients.items():
            try:
                result.append(f"{cid} -> {sock.getpeername()}")
            except Exception as e:
                result.append(f"{cid} -> Disconnected")
        return result


def remove_client(client_id):
    with clients_lock:
        if client_id not in clients:
            print("[*] No client with uuid %s" % client_id)
            return
        clients.pop(client_id)
        print("[*] Client with uuid %s removed" % client_id)


def service_connection(sock):
    try:
        data = sock.recv(1024)

        if data:
            print(f"[>] {data.decode(errors='ignore')}")
        else:
            raise ConnectionError("Client disconnected")

    except Exception as e:
        print(f"[!] Client error: {e}")
        clients.discard(sock)
        selector.unregister(sock)
        sock.close()


def handle_tls(sock):
    try:
        sock.do_handshake()
        print("[+] TLS established")

        # add to client pool
        clients.add(sock)

        selector.modify(
            sock,
            selectors.EVENT_READ,
            data=service_connection,
        )

    except ssl.SSLWantReadError:
        return

    except ssl.SSLWantWriteError:
        return

    except Exception as e:
        print(f"[!] TLS handshake failed: {e}")
        selector.unregister(sock)
        sock.close()


def accept_connection(sock):
    client_socket, addr = sock.accept()

    print("[*] Client %s:%s connected" % (addr[0], addr[1]))

    client_socket.setblocking(False)

    try:
        # wrap tls
        secure_client = context.wrap_socket(
            client_socket,
            server_side=True,
            do_handshake_on_connect=False,
        )

        # add to selector
        selector.register(
            secure_client,
            selectors.EVENT_READ | selectors.EVENT_WRITE,
            data=handle_tls,
        )

    except Exception as e:
        print(f"[+] TLS wrap error {e}")


def run_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        server.bind((SERVER_ADDR, SERVER_PORT))
        server.listen()
        print("[*] Server started at %s:%s" % (SERVER_ADDR, SERVER_PORT))

        # I/O listener
        server.setblocking(False)
        selector.register(server, selectors.EVENT_READ, data=accept_connection)

        # event loop
        try:
            while True:
                events = selector.select(timeout=None)
                for key, mask in events:
                    callback = key.data
                    callback(key.fileobj)
        except KeyboardInterrupt:
            print("[*] Keyboard interrupt, exiting")
        finally:
            selector.close()


if __name__ == "__main__":
    run_server()


# '''
#
#
# # wrap tls
#         with context.wrap_socket(server, server_side=True) as secure_server:
#
#             client_socket, addr = secure_server.accept()
#             print("[*] Client %s:%s connected" % (addr[0], addr[1]))
#
#             while True:
#                 # get prompt
#                 prompt = client_socket.recv(1024).decode()
#                 print(prompt, end="")
#
#                 # # enter commands
#                 # cmd = input()
#                 # client_socket.send(cmd.encode())
#                 # resp = client_socket.recv(1024).decode()
#                 # print(resp, end="")
#
# '''
