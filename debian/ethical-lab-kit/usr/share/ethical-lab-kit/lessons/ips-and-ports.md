# IPs, ports, and services

## IP address

An **IP address** identifies a machine on a network — like `192.168.1.10` on your home LAN or `127.0.0.1` for yourself.

## Ports

A **port** is a number (1–65535) where a **service** listens:

| Port | Common service |
|------|----------------|
| 22   | SSH            |
| 80   | HTTP (web)     |
| 443  | HTTPS (web)    |

## Scanning

Tools like **nmap** ask: "Are you there?" and "Which ports are open?"

- **Host discovery** (`-sn`) — which IPs are online.
- **Port scan** — which ports respond on one IP.

## Stay legal

Only scan **your** network range (e.g. `192.168.1.0/24`) if you own that network. Adjust the third number to match your router's subnet.

Next: discover devices on your LAN with nmap.
