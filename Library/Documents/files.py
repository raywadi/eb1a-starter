# MIT License
# 
# Copyright (c) 2026 EB1A Starter contributors
# 
# Permission is hereby granted, free of charge, to any person obtaining a copy of this software and
# associated documentation files (the "Software"), to deal in the Software without restriction, including
# without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the
# following conditions:
# 
# The above copyright notice and this permission notice shall be included in all copies or substantial
# portions of the Software.
# 
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT
# LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO
# EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER
# IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE
# USE OR OTHER DEALINGS IN THE SOFTWARE.

"""Local, optional document helpers. No network, no editing sources, no deletion."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from email import policy
from email.parser import BytesParser

def require(ok, message):
    if not ok:
        raise ValueError(message)

def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda:stream.read(1<<20),b""):
            h.update(block)
    return h.hexdigest()

def write(path, text):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("x",encoding="utf-8") as stream:
        stream.write(text)

def tool(*names):
    for name in names:
        exe=shutil.which(name)
        if exe:
            return exe
    raise RuntimeError("Missing local tool: "+names[0]+". See the document guide for alternatives.")

def inventory(src):
    require(src.is_dir(),"Inventory needs a folder.")
    seen={}
    rows=[]
    for p in sorted(src.rglob("*")):
        name=p.relative_to(src).as_posix()
        if p.is_symlink():
            rows.append(dict(path=name,status="symlink skipped"))
        elif p.is_file():
            try:
                h=digest(p)
                rows.append(dict(path=name,bytes=p.stat().st_size,sha256=h,
                                 identical_to=seen.get(h),status="content not reviewed"))
                seen.setdefault(h,name)
            except OSError as e:
                rows.append(dict(path=name,status="unreadable",reason=e.strerror))
    return json.dumps(rows,ensure_ascii=False,indent=2)

def docx(src):
    def tag(e):
        return e.tag.rsplit('}',1)[-1]
    def line(e):
        k=tag(e)
        if k in ("t","delText","instrText"):return e.text or ''
        if k in ("br","cr"):return "\n"
        if k=="tab":return "\t"
        text="".join(line(a) for a in e)
        if k in ("del","ins","moveFrom","moveTo","instrText"):
            return "["+k+"]"+text+"[/"+k+"]"
        if k=="tc":return text.strip()+" | "
        if k in ("p","tr"):return text+"\n"
        return text
    with zipfile.ZipFile(src) as z:
        require("word/document.xml" in z.namelist(),"Not a readable Word DOCX.")
        parts=[n for n in z.namelist() if re.fullmatch(r"word/(document|header\d+|footer\d+|comments|endnotes|footnotes)\.xml",n)]
        rows=["WORD SEARCH COPY. Includes revision text and private comments where present. Do not share this extract.",
              "Embedded media count: "+str(sum(n.startswith('word/media/') for n in z.namelist()))]
        for n in sorted(parts,key=lambda x:(x!="word/document.xml",x)):
            require(z.getinfo(n).file_size<50000000,"XML part too large. Inspect in Word.")
            data=z.read(n)
            require(b'<!DOCTYPE' not in data.upper(),"Unexpected XML declaration. Inspect manually.")
            root=ET.fromstring(data)
            if n=="word/document.xml":root=next(x for x in root if tag(x)=="body")
            rows.append("\n=== "+n+" ===")
            for i,x in enumerate(root,1):
                text=line(x).strip()
                if text:rows.append(f"{tag(x)} {i} | "+text)
        return "\n".join(rows)

def read(src):
    suffix=src.suffix.lower()
    if suffix==".pdf":
        from pypdf import PdfReader
        r=PdfReader(src)
        require(not r.is_encrypted,"Protected PDF. Ask for an authorized readable copy.")
        lines=["PDF SEARCH COPY. Check the page images for layout, marks, tables and signatures."]
        for i,page in enumerate(r.pages,1):
            try:
                text=(page.extract_text() or '').strip()
                if len(text)<80:text="[Sparse text. Check page image or OCR.]\n"+text
            except Exception as e:
                text="[Extraction failed on this page: "+type(e).__name__+"]"
            lines.append(f"=== PDF page {i} ===\n{text}")
        return "\n\n".join(lines)
    if suffix==".docx":return docx(src)
    if suffix==".eml":
        m=BytesParser(policy=policy.default).parsebytes(src.read_bytes())
        lines=[key+": "+str(m.get(key,"")) for key in ["From","To","Date","Subject","Message-ID"]]
        lines.extend("Attachment listed only: "+str(a.get_filename()) for a in m.iter_attachments())
        body=m.get_body(preferencelist=('plain','html'))
        lines.append("Body "+body.get_content_type()+"\n"+body.get_content() if body else "[No readable body]")
        return "\n".join(lines)
    if suffix in (".md",".txt"):return src.read_text(encoding="utf-8")
    raise ValueError("For a legacy .doc convert to .docx first. Use OCR for images.")

def render(src,out,first,last,dpi):
    require(src.suffix.lower()=='.pdf' and first>=1 and (last is None or last>=first),"Check PDF page range.")
    exe=tool("pdftoppm")
    out.mkdir(parents=True,exist_ok=False)
    subprocess.run([exe,'-png','-r',str(dpi),'-f',str(first)]+(['-l',str(last)] if last else [])+
                   [str(src),str(out/'page')],check=True,timeout=600)
    pages=sorted(out.glob('page-*.png'),key=lambda x:int(x.stem.split('-')[-1]))
    require(pages,"No images rendered.")
    if last:require(len(pages)==last-first+1,"Incomplete range. Inspect the output folder.")
    return pages

def office(src,out):
    require(src.suffix.lower() in ('.doc','.docx','.odt','.rtf'),"Expected a local Word, RTF or ODT file.")
    ext=out.suffix.lower()[1:]
    require(ext in ('pdf','docx') and src.suffix.lower()!=out.suffix.lower(),"Choose a new .pdf or .docx format.")
    with tempfile.TemporaryDirectory() as d:
        tmp=Path(d)
        subprocess.run([tool("soffice","libreoffice"),"-env:UserInstallation="+(tmp/'profile').as_uri(),
                        "--headless","--convert-to",ext,"--outdir",str(tmp),str(src)],check=True,timeout=180)
        converted=tmp/(src.stem+"."+ext)
        require(converted.is_file() and converted.stat().st_size>0,"Conversion failed. Try the native application.")
        if ext=='pdf':
            with converted.open('rb') as f:require(f.read(5)==b'%PDF-',"Invalid PDF.")
        else:require(zipfile.is_zipfile(converted),"Invalid DOCX.")
        out.parent.mkdir(parents=True,exist_ok=True)
        with converted.open('rb') as a,out.open('xb') as b:shutil.copyfileobj(a,b)

def handoff(src,out):
    entries=json.loads(src.read_text(encoding="utf-8"))
    require(isinstance(entries,list) and entries,"Expected a nonempty JSON list.")
    planned=[]
    names=set()
    for row in entries:
        require(isinstance(row,dict) and row.get('reviewed') is True,"Every item needs an explicit reviewed flag.")
        name=row['name']
        require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._ -]*\.(pdf|docx|png|jpg|txt|md)',name,re.I) and
                name.lower() not in names,"Use unique, plain destination filenames.")
        rel=Path(row['path'])
        require(not rel.is_absolute() and '..' not in rel.parts,'Use paths relative to the manifest.')
        p=src.parent/rel
        require(p.is_file() and not p.is_symlink() and src.parent in p.resolve().parents,"Invalid source.")
        require(p.suffix.lower()==Path(name).suffix.lower(),"Do not relabel formats.")
        require(digest(p)==row['sha256'],"File changed. Re-review before copying.")
        names.add(name.lower())
        planned.append((p,name,row['sha256']))
    out.mkdir(parents=True,exist_ok=False)
    for p,name,h in planned:
        with p.open("rb") as a,(out/name).open("xb") as b:shutil.copyfileobj(a,b)
        require(digest(out/name)==h,"Copy failed verification. Do not share this folder.")
    write(out/'CONTENTS.txt',"\n".join(n+"  "+h for _,n,h in planned)+"\n")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=["inventory","read","render","ocr","office","handoff"])
    p.add_argument("input",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--first",type=int,default=1)
    p.add_argument("--last",type=int)
    p.add_argument("--lang",default="eng")
    args=p.parse_args()
    src=args.input.resolve(strict=True)
    out=args.output.absolute()
    require(not out.exists() and not out.is_symlink(),"Choose a fresh output. Existing files are preserved.")
    if args.command=="inventory":
        require(src not in out.resolve().parents,"Put the inventory outside the source directory.")
        write(out,inventory(src)+"\n")
    elif args.command=="handoff":handoff(src,out)
    elif args.command=="office":office(src,out)
    elif args.command=="render":render(src,out,args.first,args.last,150)
    else:
        require(out.suffix.lower()==".txt","Use a .txt output for search copies.")
        h=digest(src)
        if args.command=="read":text=read(src)
        else:
            with tempfile.TemporaryDirectory() as tmp:
                pdf=src.suffix.lower()==".pdf"
                pages=render(src,Path(tmp)/'images',args.first,args.last,300) if pdf else [src]
                rows=["OCR ONLY. Compare every cited passage with the corresponding image."]
                for i,page in enumerate(pages,args.first if pdf else 1):
                    result=subprocess.run([tool("tesseract"),str(page),"stdout","-l",args.lang],
                                          check=True,capture_output=True,timeout=180)
                    rows.append("=== OCR page "+str(i)+" ===\n"+(result.stdout.decode().strip() or '[No text detected]'))
                text="\n\n".join(rows)
        require(h==digest(src),"Source changed during processing.")
        write(out,src.name+"\nSHA-256 "+h+"\n\n"+text+"\n")
    print("Created",out)
if __name__=="__main__":
    try:main()
    except Exception as exc:
        sys.exit("Stopped. Inspect any partial output before reuse. "+str(exc))
