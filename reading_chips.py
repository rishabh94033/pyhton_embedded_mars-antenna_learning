import socket
import re

READER_IP = "10.10.10.82"
PORT = 8023

# Match ALL tag IDs in a reply (handles multiple tags in one timestamp/message)
SPECIFIC_ID_RE = re.compile(r"SpecificID\s+([0-9A-Fa-f]{8})")

# Match expired tags WITHOUT depending on 'Info,Tag'
EXPIRED_RE = re.compile(r"\bExpired\s+([0-9A-Fa-f]{8})")

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect((READER_IP, PORT))
print(f"Connected to {READER_IP}:{PORT}")

# Reader greeting
greeting = sock.recv(4096)
print("Received:", greeting.decode("ascii", errors="ignore").strip())

tag_ids = set()   # live inventory
buffer = ""

try:
    while True:
        data = sock.recv(4096)
        if not data:
            print("Connection closed by reader.")
            break

        buffer += data.decode("ascii", errors="ignore")

        # Split into complete lines, keep partial tail
        parts = re.split(r"\r?\n", buffer)
        if buffer.endswith("\n") or buffer.endswith("\r"):
            complete_lines = parts
            buffer = ""
        else:
            complete_lines = parts[:-1]
            buffer = parts[-1]

        for line in complete_lines:
            line = line.strip()
            if not line:
                continue

            changed = False

            # ADD tags (handles multiple tags per line)
            for m in SPECIFIC_ID_RE.finditer(line):
                tag_id = m.group(1).lower()
                if tag_id not in tag_ids:
                    tag_ids.add(tag_id)
                    changed = True

            # REMOVE tags (expired)
            # em = EXPIRED_RE.search(line)
            for em in EXPIRED_RE.finditer(line):
                tag_id = em.group(1).lower()
                if tag_id in tag_ids:
                    tag_ids.remove(tag_id)
                    changed = True

            if changed:
                print("Current tags:", sorted(tag_ids))

except KeyboardInterrupt:
    print("\nStopped by user.")

finally:
    sock.close()
    print("Connection closed.")
