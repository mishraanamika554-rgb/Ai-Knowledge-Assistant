from pathlib import Path
import json
try:
    from docx import Document
except ImportError:
    Document = None
try:
    import fitz
except ImportError:
    fitz = None

ROOT = Path(__file__).resolve().parents[1]; data = ROOT / "data"; data.mkdir(exist_ok=True)
docs = {
 "366pi": [("366pi Platform Overview", "366pi is the company platform for configurable identity, workflow, and partner operations. Use environments, least privilege, audit trails, and approved release procedures.\n\nFor 366pi incidents, capture tenant, correlation ID, timestamp, endpoint, and impact. Triage severity one issues immediately and attach reproducible steps.")],
 "FloCard": [("FloCard Product Guide", "FloCard provides digital card lifecycle management, controls, activation, spend limits, and secure payment workflows. Never expose full PAN or secret credentials in logs.\n\nA card can be frozen from controls, then reactivated after the risk check. Reconciliation uses transaction ID, authorization state, and settlement state.")],
 "AI": [("AI Assistant Policy", "AI answers must be grounded in approved sources, identify uncertainty, protect confidential data, and show citations. Human review is required for high-impact decisions.\n\nRetrieval augmented generation indexes documents into chunks, retrieves relevant context, and generates an answer constrained by those excerpts. Cache stable same-context queries.")],
 "API Testing": [("API Testing Playbook", "API tests should cover authentication, authorization, validation, happy paths, boundary values, rate limits, idempotency, and error contracts. Store correlation IDs with failures.\n\nContract tests verify request and response schemas between consumers and providers. Run smoke tests on deploy and regression suites before release.")]
}
chunks=[]
for domain, entries in docs.items():
    folder=data/domain; folder.mkdir(exist_ok=True)
    for idx,(title,text) in enumerate(entries,1):
        md=folder/f"{idx:02d}-{title.lower().replace(' ','-')}.md"; md.write_text(f"# {title}\n\n{text}\n",encoding="utf-8")
        if Document:
            docx=Document(); docx.add_heading(title, 0); docx.add_paragraph(text); docx.save(folder/f"{idx:02d}-{title.lower().replace(' ','-')}.docx")
        if fitz:
            pdf=fitz.open(); page=pdf.new_page(); page.insert_text((55,75), title, fontsize=18); page.insert_textbox((55,105,540,760), text, fontsize=11); pdf.save(folder/f"{idx:02d}-{title.lower().replace(' ','-')}.pdf"); pdf.close()
        chunks.append({"id":f"{domain.lower().replace(' ','-')}-{idx}","source":md.name,"title":title,"domain":domain,"section":"Overview","page":1,"tag":domain,"text":text})
(data/"chunks.json").write_text(json.dumps(chunks,indent=2),encoding="utf-8")
print(f"Generated {len(chunks)} seed documents and chunks.json in {data}")
