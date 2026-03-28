from datetime import datetime
import os
import shutil
import platform

BLOCK_LIST = [
    "facebook.com", "www.facebook.com",
    "youtube.com", "www.youtube.com",
    "instagram.com", "www.instagram.com"
]

BLOCK_START_TIME = None
LAST_SESSION_DURATION = None  # store total time after unblock
BACKUP_DIR = "/root/.hosts_blocker_backups"

def hosts_path():
    return "/etc/hosts" if platform.system() != "Windows" else r"C:\Windows\System32\drivers\etc\hosts"

def make_backup(hpath):
    os.makedirs(BACKUP_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    dst = os.path.join(BACKUP_DIR, f"hosts-backup-{ts}")
    shutil.copy2(hpath, dst)

def read_hosts(hpath):
    with open(hpath, "r", errors="ignore") as f:
        return f.read()

def write_hosts(hpath, data):
    try:
        with open(hpath, "w") as f:
            f.write(data)
    except Exception as e:
        print(f"[ERROR] Cannot write hosts file: {e}")

def block_sites():
    global BLOCK_START_TIME
    hpath = hosts_path()
    content = read_hosts(hpath)
    start, end = "# --- HOSTS BLOCKER START ---", "# --- HOSTS BLOCKER END ---"

    make_backup(hpath)
    block_lines = [f"127.0.0.1 {site}" for site in BLOCK_LIST]
    block_section = f"\n{start}\n" + "\n".join(block_lines) + f"\n{end}\n"

    if start in content and end in content:
        content = content.split(start)[0] + block_section + content.split(end)[1]
    else:
        if not content.endswith("\n"):
            content += "\n"
        content += block_section

    write_hosts(hpath, content)

    if BLOCK_START_TIME is None:
        BLOCK_START_TIME = datetime.now()

    return BLOCK_LIST

def unblock_sites():
    global BLOCK_START_TIME, LAST_SESSION_DURATION
    hpath = hosts_path()
    content = read_hosts(hpath)
    start, end = "# --- HOSTS BLOCKER START ---", "# --- HOSTS BLOCKER END ---"
    if start in content and end in content:
        new_content = content.split(start)[0] + content.split(end)[1]
        make_backup(hpath)
        write_hosts(hpath, new_content)

    # Save last session duration before resetting
    if BLOCK_START_TIME:
        delta = datetime.now() - BLOCK_START_TIME
        hours, remainder = divmod(delta.seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        LAST_SESSION_DURATION = f"{hours:02d}:{minutes:02d}:{seconds:02d}"

    BLOCK_START_TIME = None
    return []

def add_site(site):
    site = site.lower()
    if site not in BLOCK_LIST:
        BLOCK_LIST.append(site)
        block_sites()
    return BLOCK_LIST

def remove_site(site):
    site = site.lower()
    if site in BLOCK_LIST:
        BLOCK_LIST.remove(site)
        block_sites()
    return BLOCK_LIST

def get_total_blocked_time():
    # If timer running
    if BLOCK_START_TIME:
        delta = datetime.now() - BLOCK_START_TIME
        hours, remainder = divmod(delta.seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    # If session ended, return last saved session
    if LAST_SESSION_DURATION:
        return LAST_SESSION_DURATION
    return "00:00:00"
