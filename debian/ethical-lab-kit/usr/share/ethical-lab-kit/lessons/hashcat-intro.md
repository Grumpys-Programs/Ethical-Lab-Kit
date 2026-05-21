# GPU cracking with Hashcat

**Hashcat** uses your CPU/GPU to test hashes very quickly. It supports hundreds of hash **modes** (`-m`).

## Install

Install **hashcat** from this lesson if it is not already present.

## Start safely

1. Open the helper → show `--help`.
2. Identify hash **mode** for your lab hash (see hashcat example hashes online).
3. Run a tiny test: `hashcat -m 0 -a 0 hash.txt wordlist.txt` (mode 0 = MD5 — lab only).

## FydeOS note

GPU acceleration may be limited in a Linux container. CPU mode still works for learning.

Use the lab dialog to paste output showing hashcat started and recognized your hash file.
