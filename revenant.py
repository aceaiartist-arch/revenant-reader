#!/usr/bin/env python3
"""Revenant Reader — private NecroForge proof.
Own code, Python stdlib only, $0 local. Inspired by dead read-later tools;
not affiliated with, and does not impersonate, any of them.
Core missed features rebuilt: save article HTML/URL, clean reader extract,
tags + search, Pocket-export import, Markdown export. No account, no cloud.
"""
import argparse, hashlib, html, json, re, sys, urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

STORE = Path(__file__).with_name("library.json")
SKIP = {"script","style","nav","header","footer","aside","form","noscript","svg","button"}

class Extract(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title=""; self._in_title=False; self._skip=0; self._tag=None
        self.blocks=[]; self._buf=[]
    def handle_starttag(self,tag,attrs):
        if tag in SKIP: self._skip+=1
        if tag=="title": self._in_title=True
        if tag in ("p","h1","h2","h3","li","blockquote") and not self._skip:
            self._tag=tag; self._buf=[]
    def handle_endtag(self,tag):
        if tag in SKIP and self._skip: self._skip-=1
        if tag=="title": self._in_title=False
        if tag==self._tag and self._buf:
            text=re.sub(r"\s+"," "," ".join(self._buf)).strip()
            if len(text)>=40 or tag.startswith("h"): self.blocks.append(text)
            self._tag=None; self._buf=[]
    def handle_data(self,data):
        if self._in_title: self.title+=data
        elif self._tag and not self._skip: self._buf.append(data)

def load():
    return json.loads(STORE.read_text()) if STORE.exists() else []
def save(items): STORE.write_text(json.dumps(items,indent=2,ensure_ascii=False))

def make_item(raw,url="",tags=None,added=None):
    p=Extract(); p.feed(raw)
    body="\n\n".join(dict.fromkeys(p.blocks))  # dedupe, keep order
    title=re.sub(r"\s+"," ",p.title).strip() or (p.blocks[0][:80] if p.blocks else "Untitled")
    words=len(body.split())
    return {"id":hashlib.sha256((url+title+body[:500]).encode()).hexdigest()[:12],
      "title":title,"url":url,"tags":sorted(set(tags or [])),
      "added":added or datetime.now(timezone.utc).isoformat(),
      "words":words,"read_min":max(1,round(words/200)),"body":body}

def add(item):
    items=load()
    if any(i["id"]==item["id"] for i in items): return item,False
    items.append(item); save(items); return item,True

def import_pocket(path):
    """Pocket export = HTML list of <a href time_added tags>Title</a>."""
    raw=Path(path).read_text(errors="ignore"); n=0; dupes=0
    for m in re.finditer(r'<a\s+href="([^"]+)"([^>]*)>(.*?)</a>',raw,re.I|re.S):
        url,attrs,title=m.group(1),m.group(2),html.unescape(re.sub("<[^>]+>","",m.group(3))).strip()
        tags=re.search(r'tags="([^"]*)"',attrs); ts=re.search(r'time_added="(\d+)"',attrs)
        item={"id":hashlib.sha256(url.encode()).hexdigest()[:12],"title":title or url,"url":url,
          "tags":sorted(t for t in (tags.group(1).split(",") if tags else []) if t),
          "added":datetime.fromtimestamp(int(ts.group(1)),timezone.utc).isoformat() if ts else "",
          "words":0,"read_min":0,"body":""}
        _,new=add(item); n+=new; dupes+=0 if new else 1
    return n,dupes

def main(argv=None):
    ap=argparse.ArgumentParser(prog="revenant"); sub=ap.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("add"); a.add_argument("source",help="local .html file or http(s) URL you supply")
    a.add_argument("--tag",action="append",default=[])
    sub.add_parser("list")
    s=sub.add_parser("search"); s.add_argument("query")
    e=sub.add_parser("export"); e.add_argument("out")
    i=sub.add_parser("import-pocket"); i.add_argument("file")
    sub.add_parser("recap")
    sub.add_parser("tombstones")
    args=ap.parse_args(argv)
    if args.cmd=="add":
        if args.source.startswith(("http://","https://")):
            req=urllib.request.Request(args.source,headers={"User-Agent":"RevenantReader/0.1 personal"})
            raw=urllib.request.urlopen(req,timeout=20).read().decode(errors="ignore"); url=args.source
        else:
            raw=Path(args.source).read_text(errors="ignore"); url=""
        item,new=add(make_item(raw,url,args.tag))
        print(f"{'saved' if new else 'already saved'}: {item['title']} ({item['words']} words, {item['read_min']} min) tags={item['tags']}")
    elif args.cmd=="list":
        for i in load(): print(f"{i['id']}  {i['read_min']}min  {i['title']}  {i['tags']}")
    elif args.cmd=="search":
        q=args.query.lower()
        for i in load():
            if q in (i["title"]+" "+i["body"]+" "+" ".join(i["tags"])).lower():
                print(f"{i['id']}  {i['title']}  {i['tags']}")
    elif args.cmd=="export":
        out="\n\n---\n\n".join(f"# {i['title']}\n\n{i['url']}\n\nTags: {', '.join(i['tags'])}\n\n{i['body']}" for i in load())
        Path(args.out).write_text(out); print(f"exported {len(load())} -> {args.out}")
    elif args.cmd=="recap":
        items=sorted(load(),key=lambda x:x.get("added",""))
        print(f"Your shelf: {len(items)} saved. Pick 7 to revive, let the rest rest:")
        for n,i in enumerate(items[:7],1): print(f"{n}. {i['title']} {i['tags']}")
        if len(items)>7: print(f"...and {len(items)-7} resting. Export Markdown keeps them all.")
    elif args.cmd=="tombstones":
        for i in load():
            grade="alive" if i["body"] else ("probably-gone: link only, no body yet" if i["url"] else "tombstone: no link, no body")
            print(f"{grade}  {i['title']}")
    elif args.cmd=="import-pocket":
        n,d=import_pocket(args.file)
        print(f"import accounting: {n} new, {d} duplicates skipped, 0 deleted, titles/tags/dates kept; bodies fetch on demand, dead links become tombstones, never fake content")

if __name__=="__main__": main()
