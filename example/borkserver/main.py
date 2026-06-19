import os
import socket
import threading
from typing import Final

from dockeradapter import dockeradapter

HOST: Final[str] = os.environ.get('HOST', '127.0.0.1')
PORT: Final[str] = os.environ.get('PORT', '80')

CHUNK_SIZE: Final[int] = int(os.environ.get('CHUNK_SIZE', 1024))

def bork(conn: socket.socket) -> None:
    data: bytes = conn.recv(CHUNK_SIZE)
    conn.sendall(data.strip() + b', bork, bork, bork\n')

def bork_loop(s: socket.socket) -> None:
    while True:
        try:
            s.listen()
            conn, _ = s.accept()

            with conn:
                bork(conn)
        except Exception as e:
            print(f'Bork failed: {e}')

def init_bork_loop() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, int(PORT)))
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        bork_loop(s)

def main() -> None:
    threading.Thread(target=init_bork_loop, daemon=True).start()
    dockeradapter.kill.wait()

if __name__ == '__main__':
    main()
