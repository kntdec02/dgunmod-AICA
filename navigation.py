"""Bounded, deterministic static navigation for a validated local corpus.

Pages are a projection, not authority. No writes occur in this module.
"""
import re
from urllib.parse import quote

MIN_BYTES=800
MAX_BYTES=8000


def label(text, limit=120):
    clean=" ".join(str(text).split())
    clean=re.sub(r"([\\`*_{}\[\]<>#|])",r"\\\1",clean)
    raw=clean.encode("utf-8")
    return clean if len(raw)<=limit else raw[:limit-3].decode("utf-8","ignore")+"..."


def make_pages(c, budget=2200):
    if type(budget) is not int or not MIN_BYTES<=budget<=MAX_BYTES:
        raise ValueError(f"page budget must be {MIN_BYTES}..{MAX_BYTES} UTF-8 bytes")
    by={}
    for i,row in sorted(c.rows.items()):
        by.setdefault(row["topic"],[]).append(i)
    pages={}
    topic_links=[]

    def pack(prefix, first, title, rows, base):
        # Reserve exact conservative navigation overhead before assigning rows.
        # 50,000 records is Corpus's maximum, hence a five-digit page suffix suffices.
        reserve=180
        header=f"{title}\n\n{base}\n\n"
        chunks=[]
        buf=[]
        used=len(header.encode())+reserve
        for row in rows:
            n=len(row.encode())
            if n+len(header.encode())+reserve>budget:
                raise ValueError("page cannot fit an intact item with links; increase byte budget")
            if used+n>budget:
                chunks.append(buf);buf=[];used=len(header.encode())+reserve
            buf.append(row);used+=n
        if buf or not chunks:chunks.append(buf)
        names=[first]+[f"{prefix}-{i:05d}.md" for i in range(2,len(chunks)+1)]
        for idx,body in enumerate(chunks):
            nav=[f"Page {idx+1}/{len(chunks)}", "[Home](INDEX.md)"]
            if idx:nav.append(f"[Previous]({names[idx-1]})")
            if idx+1<len(names):nav.append(f"[Next]({names[idx+1]})")
            page=header+"".join(body)+"\n"+" · ".join(nav)+"\n"
            if len(page.encode())>budget:
                raise ValueError("navigation envelope exceeded byte budget")
            pages[names[idx]]=page

    for idx,(topic,ids) in enumerate(sorted(by.items()),1):
        prefix=f"topic-{idx:05d}";first=prefix+".md"
        topic_links.append(f"- [{label(topic)}]({first}) — {len(ids)} records\n")
        lines=[]
        for i in ids:
            r=c.rows[i]; e=r["evidence"]
            source=quote(e["path"],safe="/")
            loc=f"../{source}#L{e['first']}-L{e['last']}"
            lines.append(f"- **{i}** · {r['status']} · {label(r['title'])} [source]({loc})\n")
        pack(prefix,first,"# "+label(topic),lines,
             f"{len(ids)} records. Dataset {c.version[:16]}. IDs open original evidence, not verdicts.")
    pack("topics","INDEX.md","# Knowledge directory",topic_links,
         f"{len(c.rows)} records / {len(by)} topics. Dataset {c.version[:16]}. Use topic links, then source links; all pages bounded.")
    return pages
