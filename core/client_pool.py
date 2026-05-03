import threading
import uuid

clients = {}  # id -> socket
clients_lock = threading.Lock()


def add_client(sock) -> str:
    with clients_lock:
        while True:
            client_id = str(uuid.uuid4())[:8]
            if client_id not in clients:
                clients[sock] = client_id
                return client_id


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
            print(f"[*] No client with id {client_id}")
            return
        clients.pop(client_id)
        print(f"[*] Client {client_id} removed")
