"""Rebuild the offline handbook. Tested with Python 3.12 and markdown-it-py 4.3.0.

Run: python tools/build_guide.py
Only the generated guide.html in this repository is replaced.
"""
from pathlib import Path
from html import escape
import re
from urllib.parse import unquote
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
SKILL = "skills/blender-one-take/"
CHAPTERS = [
    ("intro", "开始阅读", "README.md"),
    ("original", "00　原始任务书", "docs/00-original.md"),
    ("reading", "01　九节原文拆解", "docs/01-reading.md"),
    ("prompts", "02　分步提示词", "docs/02-prompts.md"),
    ("process", "03　七轮实拍复盘", "docs/03-making-of.md"),
    ("camera", "04　摄影与机位", "docs/04-camera.md"),
    ("handoff", "05　跨机补渲", "docs/05-handoff.md"),
    ("sound", "06　乐谱与拟音", "docs/06-sound.md"),
    ("practice", "07　安装与练习", "docs/07-practice.md"),
    ("files", "08　下载与复现", "docs/08-files.md"),
    ("notes", "09　参考与取舍", "docs/09-notes.md"),
    ("skill", "Skill 使用说明", SKILL+"SKILL.md"),
    ("brief", "空白任务书", SKILL+"assets/brief.md"),
    ("task", "换机交接单", SKILL+"assets/handoff.md"),
    ("accept", "交付验收表", SKILL+"assets/acceptance.md"),
    ("lesson", "一秒练习", SKILL+"references/first-second.md"),
    ("design", "镜头设计手册", SKILL+"references/shots.md"),
    ("transfer", "续渲命令手册", SKILL+"references/handoff.md"),
    ("export", "声音与出片手册", SKILL+"references/finish.md"),
    ("rights", "转载与许可", "LICENSE"),
    ("credits", "素材与权利", "THIRD_PARTY.md"),
    ("contribute", "一起改进", "CONTRIBUTING.md"),
    ("english", "In English", "README.en.md"),
]
index = {p:k for k, title, p in CHAPTERS}
index[SKILL+"LICENSE"] = "skill-license"
index[SKILL.rstrip("/")] = "skill"
index["guide.html"] = "intro"
index["."] = "intro"
md = MarkdownIt("commonmark", {"html":False}).enable("table")


def chapter(source):
    p = ROOT/source
    data = p.read_text(encoding="utf-8").strip()
    if p.name=="SKILL.md" and data.startswith("---\n"):
        data=data.split("\n---",1)[1].strip()
        data+="\n\n参阅[独立 Skill 许可](LICENSE)。"
    if p.name=="LICENSE":
        data="# "+data.splitlines()[0]+"\n\n"+"\n\n".join(escape(s) for s in data.splitlines()[1:] if s.strip())
    tokens=md.parse(data)
    for t in tokens:
        for child in t.children or []:
            for attr in ("href","src"):
                url=child.attrGet(attr)
                if not url or url.startswith(("#","https://","http://")):
                    continue
                u,sep,fragment=unquote(url).partition("#")
                target=(p.parent/u).resolve()
                if target != ROOT/"guide.html" and not target.exists():
                    raise ValueError(f"Missing link in {source}: {u}")
                key=target.relative_to(ROOT).as_posix()
                path="#"+index[key] if key in index else key+sep+fragment
                if target.is_dir() and key not in index:
                    path+="/"
                child.attrSet(attr,path)
    view=md.renderer.render(tokens,md.options,{})
    def grid(m):
        content=m[0]
        mode="photos" if "<img " in content else "sheet"
        return '<div class="table '+mode+'">'+content+'</div>'
    view=re.sub(r"<table>.*?</table>",grid,view,flags=re.S)
    return view.replace('<img ','<img loading="lazy" decoding="async" ')


def build():
    items=CHAPTERS+[("skill-license","Skill 许可",SKILL+"LICENSE")]
    nav=[]; book=[]
    for n,(key,title,file) in enumerate(items):
        if n in (0,11,19):
            nav.append(f'<div class="part">{ {0:"项目课堂",11:"可复用工具",19:"附录"}[n] }</div>')
        nav.append(f'<a href="#{key}">{title}</a>')
        prev=f'<a href="#{items[n-1][0]}">← {items[n-1][1]}</a>' if n else '<span></span>'
        nxt=f'<a href="#{items[n+1][0]}">{items[n+1][1]} →</a>' if n<len(items)-1 else '<a href="#intro">回到首页 ↑</a>'
        book.append(f'<article id="{key}" data-name="{title}"{"" if n==0 else " hidden"}><div class="source"><small>WATER SEVEN　/　06:41</small><a href="{file}" download>下载原文 ↓</a></div>{chapter(file)}<div class="ends">{prev}{nxt}</div></article>')
    template=Path(__file__).with_name("guide.html.in").read_text(encoding="utf-8")
    result=template.replace("@@NAV@@","".join(nav)).replace("@@BOOK@@","\n".join(book))
    (ROOT/"guide.html").write_text(result,encoding="utf-8",newline="\n")
    print("Built",len(book),"sections")


if __name__=="__main__":
    build()
