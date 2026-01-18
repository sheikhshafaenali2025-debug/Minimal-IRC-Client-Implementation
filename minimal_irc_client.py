import socket
import sys
import threading
import argparse
import time
from datetime import datetime

# --- Configuration & Colors ---
class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    GREEN = "\033[92m"    # Join/Success
    CYAN = "\033[96m"     # General Info
    YELLOW = "\033[93m"   # My Messages
    MAGENTA = "\033[95m"  # Server/System
    RED = "\033[91m"      # Errors

def log(msg, color=Colors.RESET, logfile=None):
    timestamp = datetime.now().strftime("%H:%M:%S")
    line = f"[{timestamp}] {color}{msg}{Colors.RESET}"
    print(line)
    if logfile:
        with open(logfile, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] {msg}\n")

class IRCClient:
    def __init__(self, server, port, channel, nick, verbose=False, logfile=None):
        self.server = server
        self.port = port
        self.channel = channel
        self.nick = nick
        self.sock = None
        self.running = True
        self.is_connected = False
        self.verbose = verbose
        self.logfile = logfile

    def connect(self):
        """Establishes TCP connection and performs IRC Handshake."""
        try:
            log(f"Connecting to {self.server}:{self.port}...", Colors.CYAN, self.logfile)
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((self.server, self.port))
            
            # Handshake
            self.send_raw(f"USER {self.nick} 0 * :PythonRawSocketClient")
            self.send_raw(f"NICK {self.nick}")
            
            self.is_connected = True
            log("Connection established. Waiting for welcome...", Colors.GREEN, self.logfile)
            
        except Exception as e:
            log(f"Connection failed: {e}", Colors.RED, self.logfile)
            sys.exit(1)

    def send_raw(self, text):
        """Sends raw text to the socket with correct line endings."""
        if self.sock:
            try:
                self.sock.sendall(f"{text}\r\n".encode("utf-8"))
            except BrokenPipeError:
                log("Socket closed unexpectedly.", Colors.RED, self.logfile)
                self.running = False

    def send_message(self, msg):
        """Sends a PRIVMSG to the current channel."""
        if not self.is_connected:
            log("Not connected.", Colors.RED, self.logfile)
            return
        
        self.send_raw(f"PRIVMSG {self.channel} :{msg}")
        log(f"<{self.nick}> {msg}", Colors.YELLOW, self.logfile)

    def listen_loop(self):
        """Background thread: Listens for server data."""
        buffer = ""
        while self.running:
            try:
                chunk = self.sock.recv(4096).decode("utf-8", errors="ignore")
                if not chunk:
                    log("Server closed connection.", Colors.RED, self.logfile)
                    self.running = False
                    break
                
                buffer += chunk
                while "\r\n" in buffer:
                    line, buffer = buffer.split("\r\n", 1)
                    self.handle_server_line(line)
            except OSError:
                break
        
        print("\nPress Enter to exit...")

    def handle_server_line(self, line):
        """Parses raw IRC protocol messages."""
        if line.startswith("PING"):
            payload = line.split(" ", 1)[1]
            self.send_raw(f"PONG {payload}")
            return

        parts = line.split(" ")

        # End of MOTD -> Auto Join Channel
        if len(parts) > 1 and parts[1] in ("376", "422"):
            log(f"Joined server. Joining {self.channel}...", Colors.CYAN, self.logfile)
            self.send_raw(f"JOIN {self.channel}")

        # Nickname conflict
        elif len(parts) > 1 and parts[1] == "433":
            self.nick += "_"
            self.send_raw(f"NICK {self.nick}")
            log(f"Nickname in use, switched to {self.nick}", Colors.YELLOW, self.logfile)

        # Chat messages
        elif "PRIVMSG" in parts:
            try:
                prefix = parts[0]
                sender = prefix.split("!")[0][1:]
                msg_start_index = line.find(" :")
                message = line[msg_start_index + 2:]
                color = Colors.MAGENTA if self.nick in message else Colors.RESET
                log(f"<{sender}> {message}", color, self.logfile)
            except:
                log(line, Colors.RESET, self.logfile)

        # User list (353)
        elif len(parts) > 1 and parts[1] == "353":
            names = line.split(":", 2)[2]
            log(f"Users in {self.channel}: {names}", Colors.CYAN, self.logfile)

        elif "ERROR" in line:
            log(line, Colors.RED, self.logfile)
        else:
            if self.verbose:
                log(line, Colors.MAGENTA, self.logfile)

    def input_loop(self):
        """Main thread: Handles user input."""
        print(f"{Colors.BOLD}--- Minimal IRC Client ---{Colors.RESET}")
        print(f"Commands: /join #chan, /quit, /msg <nick> <text>, /names, /help")
        
        while self.running:
            try:
                msg = input()
                
                if msg.lower().startswith("/quit"):
                    self.send_raw("QUIT :Bye!")
                    self.running = False
                    self.sock.close()
                    break
                
                elif msg.lower().startswith("/join"):
                    parts = msg.split()
                    if len(parts) > 1:
                        new_chan = parts[1]
                        self.send_raw(f"PART {self.channel}")
                        self.channel = new_chan
                        self.send_raw(f"JOIN {self.channel}")
                        log(f"Switched to {self.channel}", Colors.CYAN, self.logfile)
                    else:
                        log("Usage: /join #channel", Colors.RED, self.logfile)

                elif msg.lower().startswith("/msg"):
                    parts = msg.split(" ", 2)
                    if len(parts) >= 3:
                        target, message = parts[1], parts[2]
                        self.send_raw(f"PRIVMSG {target} :{message}")
                        log(f"[PM to {target}] {message}", Colors.YELLOW, self.logfile)
                    else:
                        log("Usage: /msg <nick> <message>", Colors.RED, self.logfile)

                elif msg.lower().startswith("/names"):
                    self.send_raw(f"NAMES {self.channel}")

                elif msg.lower().startswith("/help"):
                    log("Commands: /join #chan, /quit, /msg <nick> <text>, /names, /help", Colors.CYAN, self.logfile)

                else:
                    if msg.strip():
                        self.send_message(msg)

            except (EOFError, KeyboardInterrupt):
                self.running = False
                break

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Minimal Raw Socket IRC Client")
    parser.add_argument("--server", default="irc.libera.chat", help="IRC Server Host")
    parser.add_argument("--port", type=int, default=6667, help="IRC Server Port")
    parser.add_argument("--channel", default="#test-channel-123", help="Channel to join")
    parser.add_argument("--nick", default=f"PyGuest{int(time.time())%1000}", help="Nickname")
    parser.add_argument("--verbose", action="store_true", help="Show all server messages")
    parser.add_argument("--logfile", default=None, help="Save chat log to file")

    args = parser.parse_args()

    client = IRCClient(args.server, args.port, args.channel, args.nick, args.verbose, args.logfile)
    client.connect()

    t = threading.Thread(target=client.listen_loop, daemon=True)
    t.start()

    client.input_loop()