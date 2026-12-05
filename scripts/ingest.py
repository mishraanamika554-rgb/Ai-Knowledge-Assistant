from pathlib import Path
import json, re
ROOT=Path(__file__).resolve().parents[1]; data=ROOT/"data"; chunks=[]
data.mkdir(exist_ok=True)
for p in data.rglob("*.md"):
    text=p.read_text(encoding="utf-8"); domain=p.parent.name; title=re.sub(r"[-_]", " ", p.stem).title()
    lines=text.splitlines(); sections=[]; current_title="Document"; current=[]
    question_pattern=re.compile(r"^\s*(?:(?:\d+\.|Q\d+\.)\s+.+|(?:What|How|Is|Can|Who|Where|Why)\s+.+)\?\s*$", re.IGNORECASE)
    for line in lines:
        if question_pattern.match(line):
            if current: sections.append((current_title, current))
            current_title=line.strip(); current=[line]
        elif current or line.strip():
            current.append(line)
    if current: sections.append((current_title, current))
    if not sections: sections=[("Document", lines)]
    for n,(section,section_lines) in enumerate(sections,1):
        section_text=" ".join(line.strip() for line in section_lines if line.strip())
        chunks.append({"id":f"{p.stem}-{n}","source":p.name,"title":title,"domain":domain,"section":section,"page":n,"tag":domain,"text":section_text})
(data/"chunks.json").write_text(json.dumps(chunks,indent=2),encoding="utf-8"); print(f"Indexed {len(chunks)} chunks")
