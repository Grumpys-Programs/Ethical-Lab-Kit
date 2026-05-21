# Ethical Lab Kit — User Guide & Tutorial

**Install tools. Learn ethically. Practice safely.**

**Official project:** [https://github.com/Grumpys-Programs/Ethical-Lab-Kit](https://github.com/Grumpys-Programs/Ethical-Lab-Kit)  
**Download latest release (ZIP):** [Releases](https://github.com/Grumpys-Programs/Ethical-Lab-Kit/releases/latest)

This guide is for **everyone**, including people who have **never used Python** and **never opened a terminal** before. You do not need to learn programming. You only need to copy a few commands when this guide tells you to.

Ethical Lab Kit is a program with a **window you can click** (like a normal app). It helps you:

- Install security learning tools the safe way  
- Follow a **step-by-step course** with lessons and quizzes  
- Run tools with **on-screen guidance** so you see what each command does  

---

## Important — stay legal

Only use these tools on:

- Your **own** computer (for example scanning `127.0.0.1` — “this machine”)  
- Your **own lab** virtual machines  
- Websites or networks where you have **written permission**  

Do **not** scan random Wi‑Fi, websites, or strangers’ computers. That can be illegal.

---

## Do I need to know Python?

**No.**

Python is just the language this program is written in. Your computer may already have it. You will **start the program** with one command (or a small script file) — like opening any other app. You do not need to write code or understand Python.

---

## Will it work on my computer?

Ethical Lab Kit is made for **Linux**. That includes:

| Your device | Will it work? |
|-------------|----------------|
| **Ubuntu, Debian, Mint, Kali, Parrot** | Yes — best choice |
| **Chromebook / FydeOS** (with **Linux** turned on) | Yes — many tools work; some need extra download time |
| **Windows** | Use **Linux inside Windows** (see [Windows users](#windows-users-use-linux-first)) |
| **Mac** | Use a **Linux virtual machine** (see [Mac users](#mac-users-use-a-linux-virtual-machine)) |

If you are not on Linux yet, set up Linux first (links in sections below), then continue from [Put the program on your computer](#put-the-program-on-your-computer).

---

## Put the program on your computer

You should have a **folder** named something like `ethical-lab-kit` or `Kali Project` that contains files including:

- `pentest_installer.py`  
- `pentest_installer_gui.py`  
- `run_installer.sh`  
- This `README.md` file  

**How you get that folder does not matter** for using the app. For example:

- Copy it from a USB drive  
- Unzip a `.zip` file someone sent you  
- Download a zip from a website and extract it  

Remember where you put it. Examples:

- `/home/yourname/Downloads/ethical-lab-kit`  
- `/home/grumpy/Kali Project`  

You do **not** need GitHub or `git` unless someone teaching you asks for it.

### Install from a .deb package (Debian / Ubuntu / Kali)

If you have a file like `ethical-lab-kit_1.0.0-1_all.deb`, open a terminal in the folder that contains it:

```bash
sudo dpkg -i ethical-lab-kit_1.0.0-1_all.deb
sudo apt-get install -f -y
```

Or run `./install-deb.sh` from the project (see [PACKAGING_DEB.md](PACKAGING_DEB.md)).

If `sudo apt install ./file.deb` says **Unsupported file**, use `dpkg -i` instead — that is normal on some Linux setups.

Then open **Ethical Lab Kit** from your application menu, or run `ethical-lab-kit` in a terminal.

To **build** the `.deb` yourself from source, see [PACKAGING_DEB.md](PACKAGING_DEB.md).

---

## Part 1 — Open a terminal

A **terminal** is a window where you type commands. Ethical Lab Kit is started from there once; after that you mostly use the **graphical window**.

### Linux (Ubuntu, Debian, Kali, etc.)

- Press **Ctrl + Alt + T**, or  
- Open the app menu and search for **Terminal** or **Konsole**

### Chromebook / FydeOS

1. Turn on **Linux** in Settings (search “Linux” or “Crostini” in help for your device).  
2. Open **Linux terminal** (sometimes called **Penguin**).

### Windows users — use Linux first

Install **WSL** with Ubuntu (Microsoft’s guide: search “install WSL Ubuntu”). Open the **Ubuntu** app from the Start menu — that black window **is** your terminal. Use the Linux steps below inside Ubuntu.

### Mac users — use a Linux virtual machine

Install **VirtualBox** and **Ubuntu** (search “install Ubuntu in VirtualBox”). Run Ubuntu and open its **Terminal**. Use the Linux steps below inside the VM.

---

## Part 2 — Go to the program folder

In the terminal, you must **move** to the folder where Ethical Lab Kit lives.

The command is `cd` (change directory) plus the **full path** to your folder.

**Example** — if your folder is in Downloads:

```text
cd "/home/YOUR_USERNAME/Downloads/ethical-lab-kit"
```

**Example** — if your folder is named `Kali Project` on your desktop:

```text
cd "/home/YOUR_USERNAME/Kali Project"
```

Replace `YOUR_USERNAME` with your actual login name (on many Chromebooks it is the name you chose for Linux).

**Tips:**

- Paths with **spaces** must be in **quotes** (see examples above).  
- You can drag the folder into some terminals to paste the path.  
- To check you are in the right place, type:

```text
ls
```

You should see `pentest_installer.py` and `run_installer.sh` in the list.

---

## Part 3 — One-time setup (install what the program needs)

Run these **once** on your Linux system. Copy each line, press **Enter**, and wait. If it asks for a password, type your computer password (you will not see dots as you type — that is normal) and press **Enter**.

### Debian / Ubuntu / Kali / Mint / Chrome OS Linux

```text
sudo apt update
```

```text
sudo apt install -y python3 python3-tk git
```

### Fedora

```text
sudo dnf install -y python3 python3-tkinter git
```

If a line says `command not found`, ask whoever gave you the program, or search the web for “install python3” on your exact Linux version.

---

## Part 4 — Start Ethical Lab Kit (every time you use it)

Every time you want to use the program:

1. Open a **terminal**.  
2. `cd` to the program folder (Part 2).  
3. Start the app using **one** of the methods below.

### Method A — Easiest (recommended)

Type:

```text
chmod +x run_installer.sh
```

You only need `chmod` **once**. After that, start the program with:

```text
./run_installer.sh --gui
```

### Method B — Direct Python command

```text
python3 pentest_installer.py --gui
```

If that says `python3: command not found`, try:

```text
python pentest_installer.py --gui
```

### Method C — Open straight to the course

```text
python3 pentest_installer.py --learn
```

### What you should see

A window opens titled **Ethical Lab Kit**. If a welcome message appears, read it and click **Continue** or **Go to Home**.

### Do NOT do this

```text
sudo python3 pentest_installer.py --gui
```

Running with `sudo` often **breaks** the window on Linux. Run as **your normal user**. The program will ask for your password when installing tools.

### No window? Use the text menu instead

```text
python3 pentest_installer.py --cli
```

You will get a numbered menu in the terminal. Type the number and press **Enter**.

---

## Part 5 — Tutorial (first 30 minutes in the app)

Do this after the program window is open.

### 1. Home tab

- Read **Suggested next step**.  
- Click **Install starter pack** (installs nmap, whatweb, nikto, tcpdump, searchsploit).  
- Wait for the install window to finish. Errors for one or two tools on Chromebook/Linux are common — other tools may still work.

### 2. Learn tab

- Click **Learn** at the top.  
- Click **Continue learning**.  
- Read **Module 1** lessons in order.  
- Use buttons under each lesson: **Install tools**, **Launch helper**, **Mark complete**.  
- Finish with the **Module 1 review** quiz.

### 3. Your first safe scan

In Learn, open **Your first scan (localhost)**:

1. Install or launch **nmap** from the lesson buttons.  
2. In the helper, scan **`127.0.0.1` only** (your own machine).  
3. Tick the **Lab checklist** items.  
4. Click **Mark complete**.

### 4. Tools tab

- Click **Tools**.  
- Tools with **✓** are installed.  
- Click a name once to see **Details** on the right.  
- **Double-click** an installed tool to launch it.  
- Click **Installed tools** to hide tools you do not have yet.

### 5. Get help inside the app

- **Help** — how the whole app works  
- **Overview** — what pentesting means in five minutes  
- **Glossary** — word meanings  
- **New? Start here** — welcome guide again  

---

## Part 6 — What each part of the window does

### Tabs at the top

| Tab | Use it for |
|-----|------------|
| **Home** | See progress and quick buttons |
| **Tools** | Find, install, and open tools |
| **Learn** | The full course |

### Buttons you will use often

| Button | What it does |
|--------|----------------|
| **Install starter pack** | Installs five beginner tools at once |
| **Continue learning** | Jumps to your next lesson |
| **Mark complete** | Saves lesson progress |
| **Launch** | Opens a tool’s guided helper (Tools tab) |
| **Installed tools** | Shows only tools already installed |
| **Beginner mode** | Hides advanced tools (leave on at first) |
| **Check updates** | See if a newer copy of the program exists |

### Launching a tool

Most tools open a **helper** — a small guide that suggests commands. Read them before you run. On some Chromebooks you may need to **copy the command** and **paste** it into the Linux terminal yourself; the app will tell you.

---

## Part 7 — When something goes wrong

### “No module named tkinter” or GUI will not open

Run the install from Part 3 again:

```text
sudo apt install python3-tk
```

Then start with `--gui` again.

### “Permission denied” on run_installer.sh

Run once:

```text
chmod +x run_installer.sh
```

### Install says “Unable to locate package”

Your Linux does not have that tool in its app store. The program may try downloading from the internet automatically. On Chromebooks, **nikto** and **searchsploit** often install this way. If it still fails, skip that tool and continue lessons that do not need it.

### Program window is blank or closes immediately

- Do not use `sudo`.  
- Try the text menu: `python3 pentest_installer.py --cli`  
- Ask for help with your Linux version and any error text from the terminal.

### I closed the terminal — is the app still running?

The graphical window can stay open. To start again later, repeat **Part 4** (open terminal → `cd` to folder → start command).

### Where is my course progress saved?

In your home folder:

```text
/home/YOUR_USERNAME/.pentest-installer/settings.json
```

Do not delete that folder if you want to keep your progress.

---

## Part 8 — Getting a newer version of the program

You do **not** need GitHub.

1. Get a **new copy** of the folder (new zip, USB, or download).  
2. Your progress file is separate (see above) — it usually stays when you use the new folder on the same Linux user account.  
3. Or copy your old `.pentest-installer` folder into your home directory before starting the new version.

If someone set up **git** for you and the folder has a `.git` hidden folder, you can update with:

```text
cd "/path/to/your/folder"
./update.sh
```

Only use that if you were told to — it is optional.

---

## Quick reference card (print this)

```text
1. Open terminal
2. cd "/full/path/to/ethical-lab-kit"
3. python3 pentest_installer.py --gui
4. Home → Install starter pack
5. Learn → Continue learning
6. Tools → pick tool with ✓ → double-click to launch
```

---

## Extra — text-only menu (no mouse)

If you prefer the terminal menu:

```text
python3 pentest_installer.py --cli
```

Follow the numbers on screen. This is optional; the graphical app is easier for most people.

---

## Extra — list of terminal commands (optional)

| What you want | Command (after `cd` to the folder) |
|---------------|-------------------------------------|
| Open graphical app | `python3 pentest_installer.py --gui` |
| Open on Learn tab | `python3 pentest_installer.py --learn` |
| Text menu | `python3 pentest_installer.py --cli` |
| Show version | `python3 pentest_installer.py --version` |
| Check for updates | `python3 pentest_installer.py --check-updates` |

---

**Ethical Lab Kit** — you can use this whole guide without knowing Python. If you get stuck, note your device type (Chromebook, Ubuntu, etc.), the exact message on screen, and which step you were on.

---

*If you are the project creator and want to upload this to GitHub for the first time, open **PUBLISHING_GUIDE.md** in the same folder (not required for normal users).*
