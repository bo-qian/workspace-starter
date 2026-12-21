"""Deterministic offline release, using explicitly enumerated inputs only."""
from pathlib import Path
import zipfile, io, hashlib, sys, re

ROOT = Path(__file__).resolve().parent
SRC = ROOT/"src"
sys.path.insert(0,str(SRC))
from content import files, folders, put
import modules, rules, guide

VERSION = "1.0.1"
TITLE = "Workspace-Starter-"+VERSION
OUT = ROOT/"release"

def sha(b):
    return hashlib.sha256(b).hexdigest()

def archive(data, dirs):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf,"w") as z:
        for name in sorted(set(dirs) | set(data)):
            assert re.fullmatch(r"[A-Za-z0-9._/-]+",name) and not name.startswith("/") and ".." not in name
            folder = name in dirs
            entry = zipfile.ZipInfo(name + ("/" if folder else ""), (2020,1,1,0,0,0))
            entry.create_system = 3
            mode = 0o40755 if folder else (0o100755 if name.endswith((".command",".sh")) else 0o100644)
            entry.external_attr = (mode << 16) | (16 if folder else 0)
            content = b"" if folder else data[name]
            z.writestr(entry,content,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    return buf.getvalue()

def source(name):
    return (SRC/name).read_text(encoding="utf8")

def build():
    put("LICENSE",(ROOT/"LICENSE").read_text(encoding="utf8"))
    put("03_Resources/Workspace_Guide/Workspace_Manual.html",source("manual.html").replace("__PROMPT__",guide.prompt))
    put(".ai/system/scripts/workspace.py",source("workspace.py"))
    put(".ai/system/VERSION",VERSION)
    for name in list(files)+list(folders):
        folders.update(p.as_posix() for p in Path(name).parents if p.as_posix()!=".")
    names = sorted([s+"/" for s in folders if s!="98_Restricted"]+list(files))
    put(".ai/system/required.txt","\n".join(names))
    for path in files:
        assert not path.startswith("98_Restricted/")
    inner = archive({k:v.encode("utf8") for k,v in files.items()},folders)
    parts = {"Workspace.zip":inner,
             "LICENSE":files["LICENSE"].encode("utf8"),
             "Start-Windows.cmd":source("windows.cmd").replace("__SHA__",sha(inner)).replace("\n","\r\n").encode("ascii"),
             "Start-Mac.command":source("mac.command").encode("ascii"),
             "install.sh":source("install.sh").replace("__SHA__",sha(inner)).encode("ascii"),
             "README.txt":(guide.readme+"\n\nWorkspace.zip SHA-256\n"+sha(inner)+"\n").encode("utf-8-sig")}
    outer = archive({TITLE+"/"+k:v for k,v in parts.items()},[TITLE])
    OUT.mkdir(exist_ok=True)
    (OUT/"README.txt").write_bytes(parts["README.txt"])
    releases = {TITLE+".zip":outer, "Workspace-Portable-"+VERSION+".zip":inner}
    for name,content in releases.items():
        (OUT/name).write_bytes(content)
    checks = "".join(sha(content)+"  "+name+"\n" for name,content in releases.items())
    (OUT/"SHA256SUMS.txt").write_bytes(checks.encode("ascii"))
    print(len(files),"files",len(folders),"directories")
    print(checks)

if __name__=="__main__":
    build()
