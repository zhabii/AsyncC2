import socket
import ssl
import sys

SERVER_ADDR = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
SERVER_PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 5000

# TLS
KEY_PATH = "./certs/server.key"
CERT_PATH = "./certs/server.crt"

context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
context.load_cert_chain(CERT_PATH, KEY_PATH)


def run_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        server.bind((SERVER_ADDR, SERVER_PORT))
        server.listen()
        print("[*] Server started at %s:%s" % (SERVER_ADDR, SERVER_PORT))

        # wrap tls
        with context.wrap_socket(server, server_side=True) as secure_server:

            client_socket, addr = secure_server.accept()
            print("[*] Client %s:%s connected" % (addr[0], addr[1]))

            while True:
                # get prompt
                prompt = client_socket.recv(1024).decode()
                print(prompt, end="")

                # enter commands
                cmd = input()
                client_socket.send(cmd.encode())
                resp = client_socket.recv(1024).decode()
                print(resp, end="")


if __name__ == "__main__":
    run_server()
