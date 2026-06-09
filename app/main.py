import socket  # noqa: F401
import threading  
import os
import sys
import gzip

def handle_client(client_socket,directory):
    while True:
        data = client_socket.recv(1024)
        if not data:
            break
            
        response=data.decode()
        request_line = response.splitlines('\r\n')[0]
        method, path, version = request_line.split()
        accept_encoding =""
        for line in response.splitlines('\r\n'):
            if line.startswith("Accept-Encoding: "):
                accept_encoding = line.split(":", 1)[1].strip()
                break
        connection_close = False
        for line in response.splitlines('\r\n'):
            if line.startswith("Connection: "):
                connection_value = line.split(":", 1)[1].strip().lower()
                if connection_value == "close":
                    connection_close = True
        connection_header = ""
        if connection_close:
            connection_header = "Connection: close\r\n"           
        if path == "/":
            response = f"HTTP/1.1 200 OK\r\n{connection_header}\r\n"
        elif path.startswith("/echo/"):
            echo_text = path[len("/echo/"):]  
            if "gzip" in accept_encoding:
                echo_bytes = echo_text.encode()
                compressed_echo = gzip.compress(echo_bytes)
                response = f"HTTP/1.1 200 OK\r\n{connection_header}Content-Type: text/plain\r\nContent-Encoding: gzip\r\nContent-Length: {len(compressed_echo)}\r\n\r\n"    
                client_socket.sendall(response.encode()+compressed_echo)
                if connection_close:
                    break
                continue
            else:
                response = f"HTTP/1.1 200 OK\r\n{connection_header}Content-Type: text/plain\r\nContent-Length: {len(echo_text)}\r\n\r\n{echo_text}"     
        elif path.startswith("/user-agent"): 
            line= response.splitlines('\r\n')
            for l in line:
                if l.startswith("User-Agent: "):
                    user = l
                    break  
            agent = user.split(":", 1)[1].strip()
            response = f"HTTP/1.1 200 OK\r\n{connection_header}Content-Type: text/plain\r\nContent-Length: {len(agent)}\r\n\r\n{agent}"
        elif path.startswith("/files/"):    
            filename = path[len("/files/"):]
            file_path = os.path.join(directory, filename)
            if method == "GET":
                if os.path.exists(file_path):
                    with open(file_path, "r") as f:
                        content = f.read()
                    response = f"HTTP/1.1 200 OK\r\n{connection_header}Content-Type: application/octet-stream\r\nContent-Length: {len(content)}\r\n\r\n{content}"
                    client_socket.sendall(response.encode())
                    
                else:
                    response = f"HTTP/1.1 404 Not Found\r\n{connection_header}\r\n" 
            elif method == "POST":
                
                headers, body = response.split("\r\n\r\n", 1)
                with open(file_path, "wb") as f:
                    f.write(body.encode())
                response = f"HTTP/1.1 201 Created\r\n{connection_header}\r\n"    

        else:
            response = f"HTTP/1.1 404 Not Found\r\n{connection_header}\r\n"
        client_socket.sendall(response.encode())
        if connection_close:
            break
    client_socket.close()    
        
def main():
    print("Logs from your program will appear here!")
    
    directory = ""

    if len(sys.argv) > 2 and sys.argv[1] == "--directory":
        directory = sys.argv[2]

    server_socket = socket.create_server(("localhost", 4221), reuse_port=True)
    while True:
        client_socket, _ = server_socket.accept()
        thread = threading.Thread(target=handle_client, args=(client_socket,directory))
        thread.start()        


if __name__ == "__main__":
    main()
