# 💬 Minimal IRC Client — Python Socket Project

A lightweight **IRC (Internet Relay Chat) client** built entirely with **Python sockets** and **multi-threading**, without using any external libraries.  
This tool allows real-time communication with IRC servers via raw socket connections — demonstrating low-level network programming, protocol handling, and concurrency.

---

## 🚀 Features

- 🔌 **Raw TCP Socket Connection** — Connect directly to IRC servers (e.g., `irc.libera.chat`)
- 🧠 **IRC Protocol Support** — Handles commands like `PING`, `PONG`, `JOIN`, `PRIVMSG`, `NAMES`
- 🧵 **Threaded Design** — Separate threads for input and server listening
- 💾 **Optional Logging** — Save all chat logs to a file
- 🎨 **Colored Console Output** — Visual distinction for system, user, and error messages
- ⚙️ **Command-Line Arguments** — Customize server, port, nickname, and channel
- 🪶 **Zero Dependencies** — Built using only Python’s standard library

---

## 🧩 Tech Stack

| Component | Description |
|------------|-------------|
| **Python 3.x** | Core programming language |
| **socket** | For establishing network connections |
| **threading** | For handling input and server communication simultaneously |
| **argparse** | For command-line options |
| **datetime** | For timestamps and logging |

---

How It Works

The client opens a raw TCP connection to the specified IRC server.

It performs the standard IRC handshake (USER, NICK).

Once connected, it joins the specified channel.

The main thread listens for user input, while another thread continuously receives and parses server messages.

All activity is displayed with color-coded logs and optionally saved to a file.


minimal-irc-client/
│
├── irc_client.py     # Main source file (the one you provided)
├── README.md         # Documentation
└── chat.log          # (Optional) Saved chat log file

Future Improvements

🔐 SSL/TLS support (ssl.wrap_socket)

🪩 GUI client using Tkinter or PyQt

📡 Support for multiple channels at once

👥 User list auto-refresh

🕹️ Bot commands and automation support

📜 License

This project is open source and licensed under the MIT License.

👨‍💻 Author

Shafaen
