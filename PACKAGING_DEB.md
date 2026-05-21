# Building a .deb package (Debian / Ubuntu / Kali)

Ethical Lab Kit can be installed like any other Linux app using a **`.deb`** file.

## Requirements (build machine)

- Debian, Ubuntu, Kali, Mint, or similar
- `debhelper` and `build-essential`

```bash
sudo apt update
sudo apt install debhelper build-essential
```

## Build the package

From the project folder:

```bash
chmod +x build-deb.sh
./build-deb.sh
```

The `.deb` file appears in the **parent directory**, for example:

`../ethical-lab-kit_1.0.0-1_all.deb`

## Install on another machine

Copy the `.deb` file to the target system, then use **one** of these methods.

### Recommended (works everywhere)

```bash
cd /path/to/folder/with/the/deb
chmod +x install-deb.sh   # if you copied it from the project
./install-deb.sh ethical-lab-kit_1.0.0-1_all.deb
```

Or manually:

```bash
sudo dpkg -i ethical-lab-kit_1.0.0-1_all.deb
sudo apt-get install -f -y
```

The second command fixes any missing dependencies (`python3`, `python3-tk`).

### If `apt install ./file.deb` fails

Some systems (including some Chrome OS / FydeOS setups) show:

`E: Unsupported file ./ethical-lab-kit_1.0.0-1_all.deb given on commandline`

Use `dpkg -i` above instead, or the **full path**:

```bash
sudo apt install /home/YOU/Downloads/ethical-lab-kit_1.0.0-1_all.deb
```

You must `cd` to the folder that contains the `.deb` before using `./filename.deb`.

## Run after install

- Open **Ethical Lab Kit** from the application menu, or
- In a terminal: `ethical-lab-kit`

Files are installed under `/usr/share/ethical-lab-kit/`.  
User progress stays in `~/.pentest-installer/` (same as a git/zip install).

## Bump version for a new release

1. Edit `VERSION` (e.g. `1.0.1`)
2. Edit `debian/changelog` — add a new entry with version `1.0.1-1`
3. Run `./build-deb.sh` again

## Uninstall

```bash
sudo apt remove ethical-lab-kit
```

Your course progress in `~/.pentest-installer/` is not removed unless you delete that folder yourself.

## Manual build (without the script)

```bash
dpkg-buildpackage -us -uc -b
```

## Notes

- The package is **architecture: all** (pure Python + data).
- Tool installs inside the app still use `apt`, `pip`, `git`, etc. on the target system — the `.deb` only installs Ethical Lab Kit itself.
- On **FydeOS / Chrome OS Linux**, some wireless tools may still be limited; see the in-app FydeOS notice.
