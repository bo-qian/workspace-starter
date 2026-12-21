"""Verify actual archives and run installations only under a new temporary directory."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import os,sys,re,subprocess as sp,hashlib,json,shutil,datetime as dt

D=Path(__file__).resolve().parent/"release"
KIT="Workspace-Starter-1.0.1"
portable=D/"Workspace-Portable-1.0.1.zip"
WIN=os.name=="nt"

def run(cwd,cmd,ok=True,env=None):
    proc=sp.run(cmd,cwd=cwd,stdout=sp.PIPE,stderr=sp.STDOUT,env=env,timeout=60)
    if (proc.returncode==0)!=ok:
        raise RuntimeError((cmd,proc.returncode,proc.stdout.decode("utf8","replace")[-1000:]))
    return proc.stdout.decode("utf8","replace")

def check_files(dest):
    with ZipFile(portable) as z:
        for name in z.namelist():
            if name.endswith("/"):
                assert (dest/name).is_dir(),name
            else:
                assert (dest/name).read_bytes()==z.read(name),name

def main(temp):
    for line in (D/"SHA256SUMS.txt").read_text().splitlines():
        h,name=line.split()
        assert hashlib.sha256((D/name).read_bytes()).hexdigest()==h
    src=temp/"源 files & test"
    with ZipFile(D/(KIT+".zip")) as z:
        assert z.testzip() is None
        assert set(z.namelist())=={KIT+"/"+s for s in ["","README.txt","LICENSE","Start-Windows.cmd","Start-Mac.command","install.sh","Workspace.zip"]}
        for s in ["install.sh","Start-Mac.command"]:
            assert (z.getinfo(KIT+"/"+s).external_attr>>16)&0o111
        z.extractall(src)
    src=src/KIT
    assert (src/"README.txt").read_bytes()==(D/"README.txt").read_bytes()
    instructions=(src/"README.txt").read_text(encoding="utf-8-sig")
    assert instructions.count("AI 安装配置提示词 ·")==2
    assert instructions.rstrip().endswith(hashlib.sha256(portable.read_bytes()).hexdigest())
    assert ".\\Start-Windows.cmd" in instructions and 'sh install.sh "$HOME/Workspace"' in instructions
    assert (src/"LICENSE").read_bytes()==(D.parent/"LICENSE").read_text(encoding="utf8").encode("utf8")
    assert (src/"Workspace.zip").read_bytes()==portable.read_bytes()
    blacklist=r"P-20\d\d-\d{3}|2026-\d\d-|2026\d{4}|[A-Za-z]:[\\/](?:Users|Software|Work)|/(?:home|Users)/|[\w.+-]+@[\w.-]+\.[a-z]{2,}|https?://|(?:\d{1,3}\.){3}\d{1,3}|-----BEGIN .*PRIVATE|(?:sk-|ghp_|AKIA)[A-Za-z0-9_-]{12,}|(?<!\d)1[3-9]\d{9}(?!\d)|[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}"
    texts={"outer/"+p.name:p.read_text(encoding="utf-8-sig") for p in src.iterdir() if p.suffix!=".zip"}
    with ZipFile(portable) as z:
        assert z.testzip() is None and not z.comment
        for info in z.infolist():
            assert not info.extra and not info.comment
            name=info.filename
            assert ".." not in name and not name.startswith("/")
            if info.is_dir(): continue
            assert not name.startswith(("98_Restricted/",".ai/journal/",".ai/cache/",".ai/registry/","01_Projects/P-"))
            texts[name]=z.read(name).decode("utf8")
            if name.endswith(".md"):
                assert "workspace_role:" in texts[name] and "maintainer:" in texts[name]
            if name.endswith((".md",".html")):
                for ref in re.findall(r'\]\(([^)]+)\)' if name.endswith(".md") else r'href="([^"]+)"',texts[name]):
                    resolved=os.path.normpath(os.path.join(os.path.dirname(name),ref)).replace("\\","/")
                    assert resolved in z.namelist(),(name,ref)
            if name.endswith(".json"):
                json.loads(texts[name])
            if name.endswith(".py"):
                compile(texts[name],name,"exec")
    for name,data in texts.items():
        match=re.search(blacklist,name+"\n"+data,re.I)
        assert not match,(name,match.group())
    print("archives, checksums, links, privacy patterns and metadata OK",len(texts))
    target=temp/"试用 work & test"
    def install(dest,ok=True):
        if WIN:
            cmd=["cmd.exe","/d","/c","Start-Windows.cmd",str(dest)]
        else:
            cmd=["sh","install.sh",str(dest)]
        return run(src,cmd,ok)
    install(target)
    check_files(target)
    assert (target/'LICENSE').read_bytes()==(src/'LICENSE').read_bytes()
    assert "无需再次安装" in (target/"README.txt").read_text(encoding="utf8")
    install(target,False)
    check_files(target)
    empty=temp/"empty"
    empty.mkdir()
    install(empty,False)
    assert not list(empty.iterdir())
    if not WIN:
        run(src,["sh","-n","Start-Mac.command"])
        run(src,["sh","-n","install.sh"])
        fakehome=temp/"home"
        fakehome.mkdir()
        run(src,["sh","install.sh"],env=dict(os.environ,HOME=str(fakehome)))
        check_files(fakehome/"Workspace")
        run(src,["sh","Start-Mac.command",str(temp/"mac-path")])
        check_files(temp/"mac-path")
    with (src/"Workspace.zip").open("ab") as f:
        f.write(b"corrupt")
    install(temp/"blocked",False)
    assert not (temp/"blocked").exists()
    print("install, exact bytes, duplicates, empty target, tamper detection OK")
    def cli(*args,ok=True):
        return run(target,[sys.executable,".ai/system/scripts/workspace.py",*args],ok)
    cli("check")
    cli("project","Reading","论文阅读","--start","2020-02-29")
    cli("project","Writing","论文写作","--start","2020-04-01")
    cli("area","Study","日常学习")
    cli("area","Study","同名",ok=False)
    cli("area","../hack","非法路径",ok=False)
    cli("check")
    facts=target/"01_Projects/P-2020-001_Reading/.project/PROJECT.md"
    assert "P-2020-001" in facts.read_text(encoding="utf8")
    assert "{{" not in facts.read_text(encoding="utf8")
    assert (target/"01_Projects/P-2020-002_Writing/AGENTS.md").is_file()
    board=target/".dashboard/PROJECTS.md"
    with board.open("a",encoding="utf8") as f: f.write("人工更正")
    cli("index")
    assert "人工更正" in board.read_text(encoding="utf8")
    cli("event","workspace","追加事件","99_Inbox","分类")
    journal=target/".ai/journal"
    assert sum(p.read_text(encoding="utf8").count("### ") for p in (journal/"events").glob("*.md"))==4
    cli("area","Academic_Communication","学术交流")
    meetings = target/"02_Areas/Academic_Communication/group_meetings"
    folder = meetings/"20200101_Group & Reading"
    folder.mkdir(parents=True)
    (folder/"summary.md").write_text("summary")
    cli("meetings")
    assert "Group &amp; Reading" in (meetings/"INDEX.html").read_text(encoding="utf8")
    (meetings/"INDEX.html").write_text("existing")
    cli("meetings",ok=False)
    assert (meetings/"INDEX.html").read_text()=="existing"
    (journal/"events/2021-01-01.md").write_text("sample")
    assert "weekly/2020-W53" in cli("pending")
    (journal/"weekly/2020-W53.md").write_text("sample")
    assert "weekly/2020-W53" not in cli("pending")
    print("check, project, area, registry, event, ISO week boundary and pending OK")
    if "--tex" in sys.argv:
        folder=target/"03_Resources/Templates"
        for tex in folder.glob("*_LaTeX/*.tex"):
            if tex.name=="bimos-template.tex": continue
            engine="pdflatex" if tex.stem.endswith("_en") else "xelatex"
            run(tex.parent,[engine,"-interaction=nonstopmode","-no-shell-escape","-halt-on-error",tex.name])
            assert tex.with_suffix(".pdf").stat().st_size>1000
            print("compiled",tex.name)
        dest=temp/"figure_sources"
        dest.mkdir()
        shutil.copy(folder/"Scientific_Figures/plot.py",dest)
        run(dest,[sys.executable,"plot.py"],env=dict(os.environ,MPLBACKEND="Agg"))
        assert all((temp/("figures/example."+ext)).stat().st_size>1000 for ext in ["png","pdf"])
        print("figure outputs OK")

if __name__=="__main__":
    with TemporaryDirectory() as temp:
        main(Path(temp))
