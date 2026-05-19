# Discover devices on your network

Find other devices on **your home network** — not the internet at large.

## Find your network

Common home ranges:

- `192.168.1.0/24`
- `192.168.0.0/24`
- `10.0.0.0/24`

On Linux: `ip route` or `ip addr` shows your IP; the first three numbers are usually your subnet.

## Use the nmap helper

1. **Launch helper** for nmap.
2. Pick **Ping sweep (discover hosts)**.
3. Enter **your** CIDR (e.g. `192.168.1.0/24`).

## Expected output

- Multiple lines `Host is up` with IP addresses.
- Often your router is `.1`.

## If nothing appears

- Wi‑Fi isolation may block device-to-device pings.
- Try scanning only your router: `nmap -sn 192.168.1.1` (change IP).
- On FydeOS, some scan types are limited — localhost scans still work for practice.

## Lab

Complete when you have run one authorized sweep on **your** LAN and can name two IPs you found.
