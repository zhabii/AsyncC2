def get_help():
    help_text = """
    Options:
        list - list all available clients
        select [client] - connect to a client
        remove [client] - remove a client
        help - display this help menu 
    """
    return help_text


from .client_pool import list_clients


def run_menu():
    switcher = {
        "help": get_help,
        "list": list_clients,
    }

    while True:
        cmd = input("[cli] > ").strip()
        if cmd == "quit":
            break
        print(switcher.get(cmd)())


# test
if __name__ == "__main__":
    run_menu()
