import shlex
from typing import Optional

from core.client_pool import list_clients, get_client_by_id

selected_client_id = None


def get_prompt():
    global selected_client_id
    if selected_client_id:
        return f"[cli:{selected_client_id}] > "
    return "[cli] > "


def select_client(cmd: str) -> Optional[dict]:
    global selected_client_id

    try:
        cmd_args = shlex.split(cmd)

        if len(cmd_args) != 2:
            print("[!] Usage: select [client_id]")
            return None

        client_id = cmd_args[1]
        client = get_client_by_id(client_id)

        if not client:
            print("[!] No such client")
            return None

        selected_client_id = client_id
        print(f"[*] Client {client_id} selected")
        return client

    except Exception as e:
        print(f"[!] Error: {e}")


def unselect_client():
    global selected_client_id
    if selected_client_id:
        print(f"[*] Client {selected_client_id} unselected")
        selected_client_id = None
        return
    print(f"[*] No client selected")


def get_clients():
    clients = list_clients()
    if not clients:
        return "[*] No clients found"

    result = []
    for cid, data in clients.items():
        result.append(f"{cid} -> {data.get('address')}")

    return "\n".join(result)


def get_help():
    help_text = """
    Options:
        list - list all available clients
        select [client] - connect to a client
        remove [client] - remove a client
        help - display this help menu 
    """
    return help_text


def run_cli_menu():
    switcher = {
        "help": get_help,
        "list": get_clients,
    }

    while True:
        cmd = input(get_prompt()).strip()

        if cmd == "quit":
            break

        if cmd == "list":
            print(get_clients())

        if cmd == "help":
            print(get_help())

        if cmd.startswith("select"):
            select_client(cmd)

        if cmd.startswith("unselect"):
            unselect_client()


# test
if __name__ == "__main__":
    run_cli_menu()
