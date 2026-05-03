import selectors
import socket
import ssl
import sys

from core.client_pool import add_client, remove_client_by_sock
from config import settings

selector = selectors.DefaultSelector()

SERVER_ADDR = sys.argv[1] if len(sys.argv) > 1 else settings.net.address
SERVER_PORT = int(sys.argv[2]) if len(sys.argv) > 2 else settings.net.port

KEY_PATH = settings.tls.key_path
CERT_PATH = settings.tls.cert_path

context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
context.load_cert_chain(str(CERT_PATH), str(KEY_PATH))


def close_connection(sock):
    try:
        selector.unregister(sock)
    except Exception:
        pass

    try:
        sock.close()
    except Exception:
        pass


# подключение к клиенту
def service_connection(sock):
    try:
        data = sock.recv(1024)

        if data:
            print(f"[>] {data.decode(errors='ignore')}")
        else:
            raise ConnectionError("Client disconnected")

    except Exception as e:
        print(f"[!] Client error: {e}")
        close_connection(sock)


def handle_tls(sock):
    try:
        sock.do_handshake()
        print("[+] TLS established")

        client_id = add_client(sock)
        print(f"[+] Client registered: {client_id}")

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
        close_connection(sock)


def accept_connection(sock):
    client_socket, addr = sock.accept()
    print(f"[*] Client {addr[0]}:{addr[1]} connected")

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
        close_connection(client_socket)


def run_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        server.bind((SERVER_ADDR, SERVER_PORT))
        server.listen()
        print(f"[*] Server started at {SERVER_ADDR}:{SERVER_PORT}")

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
