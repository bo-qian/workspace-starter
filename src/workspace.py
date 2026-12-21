"""Optional local utility. Python 3.9+, standard library only."""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import re
import tempfile

ROOT = Path(__file__).resolve().parents[3]
KINDS = {"project": ("01_Projects", ".project/PROJECT.md", "PROJECTS"),
         "area": ("02_Areas", ".area/AREA.md", "AREAS")}
HEADER = "| ID | 名称 | 状态 | 当前重点 | 入口 |\n|---|---|---|---|---|"
START, END = "<!-- registry:start -->", "<!-- registry:end -->"

def path(name):
    p = ROOT / name
    if ".." in Path(name).parts or Path(name).is_absolute():
        raise ValueError("relative paths only")
    for part in p.relative_to(ROOT).parts:
        if part.casefold() == "98_restricted":
            raise ValueError("restricted")
    cur = ROOT
    for part in p.relative_to(ROOT).parts:
        cur /= part
        if cur.is_symlink() or (cur.exists() and cur.resolve() != cur):
            raise ValueError("linked path: " + part)
    return p

def read(name):
    return path(name).read_text(encoding="utf-8-sig")

def save(name, data):
    target = path(name)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=target.parent, delete=False) as f:
        f.write(data)
    os.replace(f.name, target)

def board(kind):
    return ".dashboard/" + KINDS[kind][2] + ".md"

def scan(kind):
    base, fact, _ = KINDS[kind]
    entries = {}
    for p in sorted(path(base).iterdir()):
        rel = p.relative_to(ROOT).as_posix()
        if p.name.startswith(".") or not path(rel).is_dir():
            continue
        src = rel + "/" + fact
        if kind == "area" and not path(src).exists():
            src = rel + "/AREA.md"
        text = read(src)
        fields = dict(re.findall(r"^(id|title|status|focus):[ \t]*(.*)$", text.split("\x60\x60\x60yaml\n",1)[-1].split("\x60\x60\x60",1)[0], re.M))
        ident = fields["id"].strip()
        if not re.fullmatch(r"P-\d{4}-\d{3}" if kind=="project" else r"A-\d{3}", ident) or ident in entries:
            raise ValueError("invalid/duplicate ID in " + src)
        if not path(rel+"/AGENTS.md").is_file():
            raise ValueError("missing AGENTS.md in " + rel)
        entries[ident] = [ident, fields["title"], fields["status"], fields.get("focus",""), src]
    return sorted(entries.values())

def index(kind, rows):
    from urllib.parse import quote
    original = read(board(kind))
    if original.count(START)!=1 or original.count(END)!=1 or original.index(START)>original.index(END):
        raise ValueError("check dashboard markers")
    table = [HEADER]
    for row in rows:
        values = [v.replace("|","\\|") for v in row[:-1]] + ["[事实](../"+quote(row[-1])+")"]
        table.append("| "+" | ".join(values)+" |")
    rendered = original.split(START)[0]+START+"\n"+"\n".join(table)+"\n"+END+original.split(END)[1]
    save(board(kind), rendered)
    save(".ai/registry/"+kind+"s/index.json",json.dumps(rows,ensure_ascii=False,indent=2)+"\n")

def log(scope, result, artifact, next_step):
    now = dt.datetime.now().astimezone()
    name = ".ai/journal/events/"+now.date().isoformat()+".md"
    file = path(name)
    with file.open("a",encoding="utf-8") as f:
        if f.tell()==0:
            f.write("---\nworkspace_role: ai_managed_durable\nsource_of_truth: true\nmaintainer: ai\n---\n\n# "+str(now.date())+"\n")
        f.write(f"\n### {now:%H:%M %z} · {scope}\n\n- {result}\n- 成果路径 {artifact}\n- 下一步 {next_step}\n")

def create(args):
    kind, slug = args.cmd,args.slug
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}",slug) or re.fullmatch(r"con|prn|nul|aux|(?:lpt|com)[0-9]",slug,re.I):
        raise ValueError("invalid slug")
    if not args.title.strip() or re.search(r"[\r\n\x60|<>]",args.title):
        raise ValueError("invalid title")
    today = dt.date.today().isoformat()
    created = args.start or today
    dt.date.fromisoformat(created)
    prefix = "P-"+created[:4]+"-" if kind=="project" else "A-"
    rows = scan(kind)
    used = read(board(kind))+"\n"+"\n".join(r[0] for r in rows)
    number = 1+max([int(n) for n in re.findall(prefix+r"(\d{3})",used)] or [0])
    if number>999:
        raise ValueError("ID range exhausted")
    ident = prefix + str(number).zfill(3)
    base,fact,_ = KINDS[kind]
    folder = base+"/"+(ident+"_" if kind=="project" else "")+slug
    def render(suffix):
        entry = read(".ai/system/templates/"+kind.upper()+suffix+".md")
        values = dict(id=ident,title=args.title,today=today,created=created)
        entry = re.sub(r"\{\{(\w+)\}\}",lambda m:values[m[1]],entry)
        return entry.replace("workspace_role: template","workspace_role: shared").replace("source_of_truth: false","source_of_truth: true") if suffix=="_TEMPLATE" else entry
    instructions, page = render("_AGENTS"), render("_TEMPLATE")
    path(folder).mkdir()
    path(folder+"/"+fact).parent.mkdir()
    path(folder+"/AGENTS.md").write_text(instructions,encoding="utf-8")
    path(folder+"/"+fact).write_text(page,encoding="utf-8")
    index(kind, scan(kind))
    log(ident,"已建档 "+args.title,folder+"/"+fact,"确认目标、标准与下一步")
    print(folder)

def periods(day):
    y,w,_=day.isocalendar()
    return ["daily/"+str(day),f"weekly/{y}-W{w:02d}",f"monthly/{day:%Y-%m}",f"yearly/{day:%Y}"]

def pending():
    current = periods(dt.date.today())
    needed = set()
    for event in path(".ai/journal/events").glob("????-??-??.md"):
        event = path(event.relative_to(ROOT))
        day = dt.date.fromisoformat(event.stem)
        if day >= dt.date.today():
            continue
        for item in periods(day):
            if item in current:
                continue
            report = path(".ai/journal/"+item+".md")
            if not report.is_file() or report.stat().st_mtime_ns < event.stat().st_mtime_ns:
                needed.add(item)
    for item in sorted(needed):
        print(item)

def meetings():
    from html import escape
    from urllib.parse import quote
    base = "02_Areas/Academic_Communication/group_meetings"
    output = base+"/INDEX.html"
    marker = "<!-- workspace-meetings -->"
    if path(output).exists() and not read(output).startswith(marker):
        raise ValueError("existing custom index; preserve it")
    items = []
    for folder in sorted(path(base).iterdir(), reverse=True):
        if not re.fullmatch(r"[0-9]{8}_.+",folder.name):
            continue
        if not path(folder.relative_to(ROOT)).is_dir():
            continue
        links = []
        for f in sorted(folder.iterdir()):
            if f.suffix.lower() in (".pdf",".tex",".pptx",".md") and not f.name.startswith(".") and path(f.relative_to(ROOT)).is_file():
                href = quote(folder.name+"/"+f.name)
                links.append(f'<li><a href="{href}">{escape(f.name)}</a></li>')
        if links:
            items.append("<h2>"+escape(folder.name)+"</h2><ul>"+"".join(links)+"</ul>")
    save(output,marker+'\n<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>组会目录</title><style>body{font:16px/1.7 system-ui;max-width:850px;margin:5% auto;padding:16px;color:#112b3b;overflow-wrap:anywhere}a{color:#146654}</style><h1>组会目录</h1>'+"".join(items)+"</html>")
    print(output)

def main():
    cli = argparse.ArgumentParser()
    commands = cli.add_subparsers(dest="cmd", required=True)
    for action in ("check","index","pending","meetings"):
        commands.add_parser(action)
    for kind in KINDS:
        p = commands.add_parser(kind)
        p.add_argument("slug")
        p.add_argument("title")
        p.add_argument("--start", help="YYYY-MM-DD")
    p = commands.add_parser("event")
    for arg in ("scope","result","artifact","next"):
        p.add_argument(arg)
    args = cli.parse_args()
    if args.cmd in KINDS:
        create(args)
    elif args.cmd=="event":
        log(args.scope,args.result,args.artifact,args.next)
    elif args.cmd=="pending":
        pending()
    elif args.cmd=="meetings":
        meetings()
    else:
        if args.cmd=="check":
            for item in read(".ai/system/required.txt").splitlines():
                if not (path(item).is_dir() if item.endswith("/") else path(item).is_file()):
                    raise ValueError("missing "+item)
        for kind in KINDS:
            rows = scan(kind)
            if args.cmd=="index":
                index(kind,rows)
            print(kind,len(rows))
        print("OK")

if __name__=="__main__":
    try:
        main()
    except (OSError,ValueError,KeyError) as exc:
        raise SystemExit("STOP: "+str(exc))
