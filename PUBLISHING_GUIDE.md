# How to Put Ethical Lab Kit on GitHub and Share It With the Community

**Your live repository:** [https://github.com/Grumpys-Programs/Ethical-Lab-Kit](https://github.com/Grumpys-Programs/Ethical-Lab-Kit)  
**Clone URL:** `https://github.com/Grumpys-Programs/Ethical-Lab-Kit.git`  
**Latest release (for users):** [Releases](https://github.com/Grumpys-Programs/Ethical-Lab-Kit/releases/latest)

This guide is for **you**, the creator, if you have **never used GitHub** or **released software** before. It walks through everything in order: account → upload → first release → telling people about it.

Your users read **README.md** (how to run the app). This file is only for **you** while publishing.

---

## What you are doing (big picture)

1. **GitHub** = a free website that stores your project files online.  
2. **Git** = a small program on your computer that sends those files to GitHub.  
3. **Release** = a tagged version (like “1.0.0”) people can download as a ZIP.  
4. **Community** = you share the link; people clone or download and follow **README.md**.

You only need to do the GitHub setup **once**. Later updates are a few commands.

---

## Before you start — checklist

- [ ] You have the **Ethical Lab Kit** folder on your computer (the one with `pentest_installer.py`).  
- [ ] You are okay with the project being **public** (anyone can see the code).  
- [ ] You have **not** put passwords, API keys, or personal files inside the folder.  
- [ ] You have about **30–60 minutes** for the first upload.

---

## Step 1 — Create a GitHub account

1. Open a browser and go to [https://github.com](https://github.com).  
2. Click **Sign up**.  
3. Choose a username (example: `grumpysec` — this will be in your links).  
4. Verify your email when GitHub asks.  
5. Log in. You are done with this step.

---

## Step 2 — Install Git on your Linux computer

Open a terminal and run:

```text
sudo apt update
sudo apt install -y git
```

Check it worked:

```text
git --version
```

You should see something like `git version 2.x.x`.

Tell Git your name (used on commits — use your real name or GitHub username):

```text
git config --global user.name "Your Name"
git config --global user.email "your-email@example.com"
```

Use the **same email** as your GitHub account if possible.

---

## Step 3 — Create a new empty repository on GitHub

1. On GitHub, click the **+** (top right) → **New repository**.  
2. **Repository name:** `Ethical-Lab-Kit` (you already use this name — good).  
3. **Description:** `Beginner-friendly ethical hacking lab — tool installer and course`  
4. Choose **Public** (so the community can see it).  
5. **Do not** check “Add a README” (you already have one).  
6. **Do not** add .gitignore on GitHub (this project includes one).  
7. Click **Create repository**.

GitHub shows a page with commands. Keep that page open — you will use the “push an existing repository” section in Step 5.

Your project URL is:

```text
https://github.com/Grumpys-Programs/Ethical-Lab-Kit
```

Git clone URL:

```text
https://github.com/Grumpys-Programs/Ethical-Lab-Kit.git
```

---

## Step 4 — Prepare your project folder on your computer

Open a terminal and go to your project:

```text
cd "/home/grumpy/Kali Project"
```

(Use your real path if it is different.)

This project already includes:

- `.gitignore` — tells Git **not** to upload junk or private progress files  
- `VERSION` — says `1.0.0` for your first release  
- `README.md` — user guide for beginners  

**Optional but recommended — add a license** so people know they may use and share it:

1. On GitHub, when viewing any popular open project, many use **MIT License**.  
2. In your folder, create a file named `LICENSE` (or on GitHub: **Add file** → **Create new file** → name `LICENSE` → choose template **MIT License** after upload).  
3. For now you can add MIT text later in Step 6 if you prefer.

---

## Step 5 — Upload your project (first time)

Still in your project folder in the terminal.

### 5a. Start Git in this folder

```text
git init
```

### 5b. Add all project files

```text
git add .
```

### 5c. Check what will be uploaded (optional)

```text
git status
```

You should **not** see `.pentest-installer/` (personal progress) — `.gitignore` blocks it.

### 5d. Save a snapshot (commit)

```text
git commit -m "First release: Ethical Lab Kit 1.0.0"
```

### 5e. Connect to GitHub and push

If this is your **first push** from this folder:

```text
git branch -M main
git remote add origin https://github.com/Grumpys-Programs/Ethical-Lab-Kit.git
git push -u origin main
```

If `git remote add` says the remote already exists, use:

```text
git remote set-url origin https://github.com/Grumpys-Programs/Ethical-Lab-Kit.git
git push -u origin main
```

**First push:** GitHub may ask you to log in:

- It may open a browser, or  
- Ask for username + **Personal Access Token** (not your normal password).

### If GitHub asks for a password

GitHub no longer accepts account passwords for `git push`. Use a **Personal Access Token**:

1. GitHub → click your profile picture → **Settings**.  
2. Left side → **Developer settings** → **Personal access tokens** → **Tokens (classic)**.  
3. **Generate new token (classic)**.  
4. Note: `ethical-lab-kit upload`.  
5. Expiration: 90 days (or longer).  
6. Check scope: **repo** (full control of private repositories).  
7. Generate and **copy the token** (you only see it once).  
8. When `git push` asks for password, **paste the token**.

After a successful push, refresh your repository page on GitHub — you should see all your files.

---

## Step 6 — Tell the app where your GitHub repo is (optional)

So **Check updates** works inside Ethical Lab Kit, edit on your machine:

File: `~/.pentest-installer/settings.json`

Add (create the file if needed):

This is already set in the project as `Grumpys-Programs/Ethical-Lab-Kit` in `branding.py`. Users can also add to `~/.pentest-installer/settings.json`:

```json
{
  "update_repo": "Grumpys-Programs/Ethical-Lab-Kit"
}
```

---

## Step 7 — Create your first release (version 1.0.0)

A **release** gives beginners a clear “Version 1.0.0” download without using Git.

### 7a. Make a version tag on your computer

In your project folder:

```text
git tag v1.0.0
git push origin v1.0.0
```

### 7b. Create the release on GitHub’s website

1. Open [https://github.com/Grumpys-Programs/Ethical-Lab-Kit](https://github.com/Grumpys-Programs/Ethical-Lab-Kit).  
2. Click **Releases** (right side, or under **Code** → **Releases**).  
3. Click **Create a new release** (or **Draft a new release**).  
4. **Choose a tag:** `v1.0.0`.  
5. **Release title:** `Ethical Lab Kit 1.0.0`  
6. **Description** — paste something like:

```text
First public release of Ethical Lab Kit.

Includes:
- Graphical app (Home, Tools, Learn tabs)
- Beginner course with modules, lessons, and quizzes
- Starter pack installer (nmap, whatweb, nikto, tcpdump, searchsploit)
- Guided command helpers for CLI tools

See README.md for full instructions (no Python experience required).
```

7. If you see **Attach binaries**, you can leave default (GitHub auto-generates **Source code zip**).  
8. Click **Publish release**.

Your download link for users who want a ZIP:

```text
https://github.com/Grumpys-Programs/Ethical-Lab-Kit/releases/latest
```

---

## Step 8 — What to share with the community

When you post anywhere (forum, Discord, school, blog), include:

1. **What it is** — one sentence: beginner ethical hacking lab installer + course.  
2. **Link to the repo** — `https://github.com/Grumpys-Programs/Ethical-Lab-Kit`  
3. **Link for non-technical users** — Releases → latest ZIP, **or** “follow README.md”  
4. **Legal line** — only test systems you own or have permission to test.  
5. **What OS works** — Linux best; Chromebook with Linux; Windows use WSL; Mac use Linux VM.

**Example post:**

> I made **Ethical Lab Kit** — a free app to install beginner security tools and follow a step-by-step ethical hacking course on Linux. No programming needed.  
> GitHub: https://github.com/Grumpys-Programs/Ethical-Lab-Kit  
> Download: https://github.com/Grumpys-Programs/Ethical-Lab-Kit/releases/latest  
> Please only use on systems you own or have permission to test.

---

## Step 9 — When you fix bugs or add features (updates)

Each time you want a new version:

1. Edit files on your computer.  
2. Bump version in `VERSION` (example: `1.0.0` → `1.1.0`).  
3. In terminal, in project folder:

```text
git add .
git commit -m "Version 1.1.0: describe what you changed"
git push
git tag v1.1.0
git push origin v1.1.0
```

4. On GitHub → **Releases** → **Create new release** for `v1.1.0`.  
5. Tell users: run `./update.sh` if they used Git, or download the new ZIP.

---

## Step 10 — GitHub features you can turn on later (optional)

| Feature | What it does |
|---------|----------------|
| **Issues** | People report bugs; you reply and fix |
| **Discussions** | Q&A forum on GitHub |
| **Wiki** | Extra docs (you already have README — optional) |
| **Star** | Users bookmark your project |

On the repo page → **Settings** → check **Issues** is enabled (default on).

---

## Common problems

### `git push` rejected or “failed”

- Make sure repository name and username match the `remote` URL.  
- Use a **Personal Access Token** instead of password.  
- Run `git pull origin main --rebase` then `git push` if GitHub says you are behind (rare on first upload).

### I uploaded something private by mistake

- Remove the file from the folder, commit again, push.  
- If it was a password, **change that password** — assume it was exposed.  
- Never commit `.pentest-installer/` (personal progress) — `.gitignore` helps.

### Repository name already taken

Pick another name: `ethical-lab-kit-grumpy`, `my-ethical-lab-kit`, etc. Update links accordingly.

### I am on Chromebook

Git works inside **Linux (Beta)** terminal the same way. Do all steps there, not in Chrome OS without Linux.

---

## Quick command cheat sheet (after first upload)

```text
cd "/path/to/ethical-lab-kit"
# ... edit files ...
git add .
git commit -m "Describe your change"
git push
```

New version release:

```text
# edit VERSION file first
git add .
git commit -m "Release 1.1.0"
git push
git tag v1.1.0
git push origin v1.1.0
# then create Release on GitHub website
```

---

## Summary — your path today

| Step | Action |
|------|--------|
| 1 | GitHub account |
| 2 | Install `git` |
| 3 | New repo `ethical-lab-kit` (public, empty) |
| 4 | `git init` → `add` → `commit` → `push` |
| 5 | Tag `v1.0.0` → **Create release** on GitHub |
| 6 | Share repo link + releases link + README |
| 7 | Later: commit → push → new tag → new release |

You do **not** need to be a Python expert to maintain this. You are sharing a folder of files and a version number each time you improve it.

Good luck with the release — **Ethical Lab Kit** is ready for the community once those steps are done.
