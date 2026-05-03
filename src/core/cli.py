from core.client_pool import list_clients

selected_client = None


def get_prompt():
    global selected_client
    if selected_client:
        return f"[cli:{selected_client}] > "
    return "[cli] > "


def get_clients():
    clients = list_clients()
    if clients:
        return clients
    else:
        return "[*] No clients found"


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
        cmd = input("[cli] > ").strip()
        if cmd == "quit":
            break

        func = switcher.get(cmd)
        if func:
            print(func())


# test
if __name__ == "__main__":
    run_cli_menu()
