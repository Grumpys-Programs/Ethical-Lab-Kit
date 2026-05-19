# Passwords vs hashes

## Passwords

A **password** is what a user types at login. Testing passwords **online** (Hydra, many login forms) sends guesses to a live service — slow, noisy, and often illegal without permission.

## Hashes

When passwords are stored responsibly, the server keeps a **hash** — a one-way fingerprint. If you obtain a hash file from a **lab** or CTF, **offline** crackers (John, Hashcat) try billions of guesses locally.

## Rules for this course

- Only crack **sample hashes** from exercises, CTFs, or files you create in a VM.
- Never use cracked passwords against accounts you do not own.
- **Online** brute force on real sites is not part of this beginner module.

Next: install **John the Ripper** and try a lab hash file.
