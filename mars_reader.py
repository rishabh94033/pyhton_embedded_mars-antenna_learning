import socket

READER_IP = "10.10.10.82"
PORT = 8023


sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect((READER_IP, PORT))
print(f"Connected to {READER_IP}:{PORT}")

greeting = sock.recv(1024)
print("Received:", greeting.decode("ascii").strip())


command = "Version()\r\n"   
sock.sendall(command.encode("ascii"))
print("Sent:", command.strip())


response = sock.recv(1024)
print("Received:", response.decode("ascii").strip())


sock.close()
print("Connection closed.")
