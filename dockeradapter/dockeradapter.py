import os
import signal
import socket
import threading
from typing import Final

HEALTH_HOST: Final[str] = os.environ.get('HEALTH_HOST', '127.0.0.1')
HEALTH_PORT: Final[str] = os.environ.get('HEALTH_PORT', '8080')

kill = threading.Event()
'''
kill : threading.Event
    Global event to signal applications should exit gracefully.
'''

def health_check(s: socket.socket) -> None:
    '''
    Sends an 'OK' response to the health check request.

    Arguments
    ---------
    s : socket.socket
        The socket to accept the health check request on.
    '''
    conn, _ = s.accept()
    conn.sendall(b'OK')

def init_health_check() -> None:
    '''
    Initializes the health check socket and listens for requests.
    '''
    global kill

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind((HEALTH_HOST, int(HEALTH_PORT)))
            s.listen()
        except Exception as e:
            print(f'Health check init failed: {e}')
            return

        while True:
            health_check(s)

def exit_gracefully(signum, frame) -> None:
    '''
    Sets the kill event to allow applications to exit gracefully.
    '''
    global kill

    kill.set()

signal.signal(signal.SIGINT, exit_gracefully)
signal.signal(signal.SIGTERM, exit_gracefully)

threading.Thread(target=init_health_check, daemon=True).start()
