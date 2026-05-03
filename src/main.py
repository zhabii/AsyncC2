import threading
from core.server import run_server
from core.cli import run_cli_menu


def main():
    cli_thread = threading.Thread(
        target=run_cli_menu,
        daemon=True,
    )
    cli_thread.start()

    run_server()


if __name__ == "__main__":
    main()
