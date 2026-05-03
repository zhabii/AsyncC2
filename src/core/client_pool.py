import socket
import threading
import uuid
from typing import Optional

clients = {}  # id -> {socket, remote addr}
clients_lock = threading.Lock()


def add_client(sock) -> str:
    """
    Add a new client to the pool
    Return the client id
    """
    with clients_lock:
        while True:
            client_id = str(uuid.uuid4())[:8]
            if client_id not in clients:
                clients[client_id] = {
                    "sock": sock,
                    "address": sock.getpeername(),
                }
                return client_id


def list_clients() -> Optional[str]:
    with clients_lock:
        if not clients:
            return None
        with clients_lock:
            result = []
            for cid, sock in clients.items():
                try:
                    result.append(f"{cid} -> {sock.getpeername()}")
                except Exception as e:
                    result.append(f"{cid} -> Disconnected")
            return "\n".join(result)


def get_client_by_id(client_id: str) -> Optional[socket.socket]:
    with clients_lock:
        return clients.get(client_id)


def remove_client_by_id(client_id) -> bool:
    with clients_lock:
        if not client_id in clients:
            return False
        clients.pop(client_id)
        return True


def remove_client_by_sock(sock) -> bool:
    with clients_lock:
        for i, s in clients.items():
            if s == sock:
                clients.pop(i)
                return True
        return False
