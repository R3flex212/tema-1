import socket
import threading

HOST = "127.0.0.1"
PORT = 3333
BUFFER_SIZE = 1024

class State:
    def __init__(self):
        self.data = {}
        self.lock = threading.Lock()

    def add(self, key, value):
        with self.lock:
            self.data[key] = value
        return "Adaugat Record"

    def get(self, key):
        with self.lock:
            if key in self.data:
                return f"DATA {self.data[key]}"
            return "ERR - cheie invalida"

    def remove(self, key):
        with self.lock:
            if key in self.data:
                del self.data[key]
                return "OK value deleted"
            return "ERR - cheie invalida"

    def list_all(self):
        with self.lock:
            if not self.data:
                return "DATA|"
            pairs = [f"{k}={v}" for k, v in self.data.items()]
            return "DATA|" + ",".join(pairs)

    def count(self):
        with self.lock:
            return f"DATA {len(self.data)}"

    def clear(self):
        with self.lock:
            self.data.clear()
            return "Toate datele vor fi sterse"

    def update(self, key, value):
        with self.lock:
            if key in self.data:
                self.data[key] = value
                return "Data updated"
            return "ERR - cheie invalida"

    def pop(self, key):
        with self.lock:
            if key in self.data:
                value = self.data.pop(key)
                return f"DATA {value}"
            return "ERR - cheie invalida"

state = State()

def process_command(command):
    parts = command.split()
    if not parts:
        return "ERROR empty command"
    
    cmd = parts[0].upper()
    
    
    if cmd == "LIST":
        return state.list_all()
    if cmd == "COUNT":
        return state.count()
    if cmd == "CLEAR":
        return state.clear()
    if cmd == "QUIT":
        return "QUIT_SIGNAL"

    # Comenzi cu parametri
    if len(parts) < 2:
        return "ERR - parametrii lipsa"

    key = parts[1]

    if cmd == "ADD" and len(parts) >= 3:
        return state.add(key, " ".join(parts[2:]))
    elif cmd == "GET":
        return state.get(key)
    elif cmd == "REMOVE":
        return state.remove(key)
    elif cmd == "UPDATE" and len(parts) >= 3:
        return state.update(key, " ".join(parts[2:]))
    elif cmd == "POP":
        return state.pop(key)
    
    return "ERROR unknown command"

def handle_client(client_socket):
    with client_socket:
        while True:
            try:
                data = client_socket.recv(BUFFER_SIZE)
                if not data:
                    break

                command_str = data.decode('utf-8').strip()
                response = process_command(command_str)

                if response == "QUIT_SIGNAL":
                    msg = "Bye!".encode('utf-8')
                    client_socket.sendall(f"{len(msg)} ".encode('utf-8') + msg)
                    break
                
                
                resp_bytes = response.encode('utf-8')
                header = f"{len(resp_bytes)} ".encode('utf-8')
                client_socket.sendall(header + resp_bytes)

            except Exception as e:
                err_msg = f"ERROR {str(e)}".encode('utf-8')
                client_socket.sendall(f"{len(err_msg)} ".encode('utf-8') + err_msg)
                break

def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((HOST, PORT))
        server_socket.listen()
        print(f"[SERVER] Pornit pe {HOST}:{PORT}")

        while True:
            client_sock, addr = server_socket.accept()
            print(f"[SERVER] Conexiune noua: {addr}")
            threading.Thread(target=handle_client, args=(client_sock,)).start()

if __name__ == "__main__":
    start_server()