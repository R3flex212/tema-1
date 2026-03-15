import socket

HOST = "127.0.0.1"
PORT = 3333
BUFFER_SIZE = 1024

def receive_full_message(sock):
    try:
        data = sock.recv(BUFFER_SIZE)
        if not data:
            return None

        string_data = data.decode('utf-8')
        parts = string_data.split(' ', 1)
        
        if not parts[0].isdigit():
            return "Protocol invalid"

        total_length = int(parts[0])
        content = parts[1] if len(parts) > 1 else ""

        while len(content.encode('utf-8')) < total_length:
            chunk = sock.recv(BUFFER_SIZE)
            if not chunk:
                break
            content += chunk.decode('utf-8')

        return content[:total_length]
    except Exception as e:
        return f"Client ERR: {e}"

def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.connect((HOST, PORT))
            print("Conectat la server.")
            print("Comenzi: ADD k v, GET k, REMOVE k, LIST, COUNT, CLEAR, UPDATE k v, POP k, QUIT")

            while True:
                user_input = input('client> ').strip()
                if not user_input:
                    continue
                
                s.sendall(user_input.encode('utf-8'))
                
                response = receive_full_message(s)
                print(f"Server: {response}")

                if user_input.upper() == 'QUIT':
                    break

        except ConnectionRefusedError:
            print("ERR: Serverul nu e pornit.")
        except Exception as e:
            print(f"ERR neasteptata: {e}")

if __name__ == "__main__":
    main()