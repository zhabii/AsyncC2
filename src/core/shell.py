import ssl


def open_shell(client_socket: ssl.SSLSocket):
    try:
        client_socket.setblocking(True)

        while True:
            cmd = input("[shell] > ").strip()

            if cmd == "quit":
                break
            if not cmd:
                continue

            client_socket.send(cmd.encode())

            response = client_socket.recv(4096)
            print(response.decode())
    except Exception as e:
        print("[!] Error: ", e)
    finally:
        client_socket.setblocking(False)
