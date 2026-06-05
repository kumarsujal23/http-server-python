import socket  # noqa: F401


def main():
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!")

    # TODO: Uncomment the code below to pass the first stage
    #
    server_socket = socket.create_server(("localhost", 4221), reuse_port=True)
    while True:
        client_socket, client_address = server_socket.accept()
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


if __name__ == "__main__":
    main()
