import socket  # noqa: F401
import threading  

def handle_client(client_socket):
    response=client_socket.recv(1024).decode()
    request_line = response.splitlines('\r\n')[0]
    method, path, version = request_line.split()
    if path == "/":
        response = "HTTP/1.1 200 OK\r\n\r\n"
    elif path.startswith("/echo/"):
        echo_text = path[len("/echo/"):]  
        response = f"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: {len(echo_text)}\r\n\r\n{echo_text}"    
    elif path.startswith("/user-agent"): 
        line= response.splitlines('\r\n')
        for l in line:
            if l.startswith("User-Agent: "):
                user = l
                break  
        agent = user.split(":", 1)[1].strip()
        response = f"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: {len(agent)}\r\n\r\n{agent}"
    else:
        response = "HTTP/1.1 404 Not Found\r\n\r\n"
    client_socket.sendall(response.encode())
    client_socket.close()
def main():
    print("Logs from your program will appear here!")

    server_socket = socket.create_server(("localhost", 4221), reuse_port=True)
    while True:
        client_socket, _ = server_socket.accept()
        thread = threading.Thread(target=handle_client, args=(client_socket,))
        thread.start()        


if __name__ == "__main__":
    main()
