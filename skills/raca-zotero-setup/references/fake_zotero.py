#!/usr/bin/env python3
"""A pretend Zotero server for offline tests. It never touches a real library.

  fake_zotero.py --library FILE [--enable-writes]      acts like pyzotero-mcp
  fake_zotero.py --official [--without TOOL ...]       only lists proposed official tools

The library is a JSON file: {"collections": [], "items": [], "faults": []}.
An item's "fulltext" is the text of its one PDF; "indexed": false means that
Zotero has not read that PDF yet. Answers have the shape and the gaps of the
real server (Pyzotero 1.18.0, Zotero 11), checked on 2026-12-26: compare them
again after an update, or these tests pass while the real library fails.
Every call is added to FILE.calls, one JSON line each.

A fault is {"tool": NAME, "call": N, "kind": KIND}; N counts calls to that tool.
  lost-reply   the change is saved, but the caller is told that it timed out
  busy         a short slowdown; the next call works
  refused      the daily limit is used up; this and later calls fail
  human-edit   a person adds the tag "added by hand" to the item just before
  half-done    set_related saves the link on the first record only, and fails
  outer-error, plain-text, empty, null, list, nothing    the change is saved, but the answer is not in the usual form
"""

import argparse
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
PROVIDERS = json.loads((HERE / "providers.json").read_text(encoding="utf-8"))
LISTS = {"collections", "tags", "creators", "identifiers", "keys", "duplicate_keys", "link", "unlink"}
OBJECTS = {"fields"}
NUMBERS = {"limit", "offset", "year", "min_citations"}
FLAGS = {"fulltext", "attach_pdf", "is_html", "confirm", "check_library", "open_access"}


# As in the real importer; other types become an article here.
BIBTEX_TYPES = {"book": "book", "techreport": "report", "report": "report"}
CSL_TYPES = {"book": "book", "report": "report"}


def names(tags):
    return [t["tag"] if isinstance(t, dict) else t for t in tags or []]


def schema(args):
    fields = {}
    needed = []
    for part in re.sub(r"\([^)]*\)", "", args).replace(" or ", ", ").split(","):
        name = part.strip()
        if not name:
            continue
        if name.endswith("*"):
            name = name[:-1]
            needed.append(name)
        kind = ("array" if name in LISTS else "object" if name in OBJECTS else
                "integer" if name in NUMBERS else "boolean" if name in FLAGS else "string")
        fields[name] = {"type": kind}
    return {"type": "object", "properties": fields, "required": needed}


class OuterError:
    """Stands for an error of the connection itself, outside the tool's answer."""


class Library:
    def __init__(self, path):
        self.path = Path(path)
        self.data = json.loads(self.path.read_text(encoding="utf-8"))
        self.log = Path(str(path) + ".calls")

    def save(self):
        self.path.write_text(json.dumps(self.data, indent=2, ensure_ascii=False), encoding="utf-8")

    def item(self, key):
        for item in self.data["items"]:
            if item["key"] == key.upper():      # like Pyzotero, which reads a key in small letters too
                return item
        raise ValueError(f"Item {key} does not exist")

    def tidy(self, item):
        """What Zotero 11 does by itself when a program changes a record: a line of Extra may become a field."""
        kept = []
        for line in (item.get("extra") or "").splitlines():
            field, _, value = line.partition(": ")
            field = {"DOI": "DOI", "Place": "place"}.get(field)
            if field and value and not item.get(field):
                item[field] = value
            else:
                kept.append(line)
        if "extra" in item:
            item["extra"] = "\n".join(kept)

    @staticmethod
    def kept(kind, fields):
        """What Zotero 11 saves of the fields: what does not fit is dropped without an error, the old value too.

        Simpler than Zotero: of the dates that it converts, only the common forms are accepted here.
        """
        fields = dict(fields)
        if fields.get("accessDate") and not re.fullmatch(r"\d{4}-\d\d-\d\d(T\d\d:\d\d(:\d\d)?(Z|[+-]\d\d:\d\d)?)?", str(fields["accessDate"])):
            fields["accessDate"] = ""
        if kind not in ("note", "attachment"):
            fields.pop("note", None)
        if kind not in ("note", "attachment", "annotation"):
            fields.pop("parentItem", None)
        fields.pop("key", None)
        return fields

    def new_key(self, letter):
        return f"{letter}{len(self.data['items']) + len(self.data['collections']) + 1:07d}"

    def path_of(self, collection):
        parent = next((c for c in self.data["collections"] if c["key"] == collection.get("parent")), None)
        return (self.path_of(parent) + "/" if parent else "") + collection["name"]

    def collection(self, spec):
        rows = self.data["collections"]
        hits = [c for c in rows if c["key"] == spec] or [c for c in rows if self.path_of(c) == spec] or \
            [c for c in rows if c["name"].casefold() == spec.casefold()]
        if not hits:
            raise ValueError(f"No collection matches {spec!r}")
        if len(hits) > 1:
            raise ValueError(f"{spec!r} names more than one collection: " +
                             ", ".join(f"{self.path_of(c)} ({c['key']})" for c in hits))
        return hits[0]["key"]

    def match(self, record):
        doi = (record.get("DOI") or "").lower()
        isbn, year = re.sub("[^0-9X]", "", record.get("ISBN") or ""), record.get("date", "")[:4]
        for item in self.data["items"]:
            if doi and (item.get("DOI") or "").lower() == doi:
                return item
            if not doi and record.get("title") and record["title"].casefold() == item.get("title", "").casefold():
                other, then = re.sub("[^0-9X]", "", item.get("ISBN") or ""), item.get("date", "")[:4]
                if isbn == other if isbn and other else not year or not then or year == then:
                    return item
        return None

    def add(self, records, a):
        targets = [self.collection(c) for c in a.get("collections") or []]
        results = []
        for record in records:
            found = None if a.get("if_exists") == "create" else self.match(record)
            if found and a.get("if_exists") == "file":
                found["collections"] = sorted({*found.get("collections", []), *targets})
                found["tags"] = sorted({*found.get("tags", []), *(a.get("tags") or [])})
                results.append({"title": found["title"], "key": found["key"], "status": "filed"})
            elif found:
                # Like the real one: the new entry's title and type, next to the key of the old record.
                results.append({"title": record.get("title", ""), "itemType": record.get("itemType", ""),
                                "key": found["key"], "status": "exists"})
            else:
                item = {"key": self.new_key("N"), "itemType": "journalArticle", **record,
                        "collections": targets, "tags": [*record.get("tags", []), *(a.get("tags") or [])]}
                self.data["items"].append(item)
                results.append({"title": item.get("title", ""), "key": item["key"], "status": "created"})
        return self.summary(results)

    @staticmethod
    def summary(results):
        kinds = [r["status"] for r in results]
        return {"counts": {k: kinds.count(k) for k in dict.fromkeys(kinds)}, "items": results}

    # ---- one method per tool ----

    def search(self, a):
        rows = [i for i in self.data["items"] if i["itemType"] not in ("note", "attachment")]
        words = (a.get("query") or "").casefold()
        fields = ("title", "creators", "date")      # the real one, too, ignores DOI and ISBN here
        if a.get("fulltext"):
            fields += ("DOI", "ISBN", "abstractNote", "publicationTitle", "extra", "fulltext")
        rows = [i for i in rows if words in " ".join(json.dumps(i.get(f, ""), ensure_ascii=False)
                                                    for f in fields).casefold()]
        if a.get("collection"):
            key = self.collection(a["collection"])
            rows = [i for i in rows if key in i.get("collections", [])]
        for tag in filter(None, (a.get("tag") or "").split(",")):
            rows = [i for i in rows if tag.strip() in names(i.get("tags"))]
        start, limit = a.get("offset") or 0, a.get("limit") or 50
        page = rows[start:start + limit]
        keep = {"key": "key", "itemType": "itemType", "title": "title", "creators": "creators", "date": "date",
                "publication": "publicationTitle", "doi": "DOI", "url": "url"}
        return {"count": len(page), "items": [{k: i.get(v, "") for k, v in keep.items()} for i in page]}

    def full(self, item):
        hidden = ("fulltext", "indexed", "annotations")
        data = {"version": 0, **{k: v for k, v in item.items() if k not in hidden}}
        return {"key": item["key"], "data": {**data, "tags": [t if isinstance(t, dict) else {"tag": t} for t in item.get("tags", [])]}}

    def pdf_of(self, item):
        return {"key": "P" + item["key"][1:], "itemType": "attachment", "title": "Full Text PDF",
                "parentItem": item["key"], "contentType": "application/pdf", "tags": []}

    def get_item(self, a):
        return self.full(self.item(a["key"]))

    def get_children(self, a):
        parent = self.item(a["key"])
        rows = [self.pdf_of(parent)] if parent.get("fulltext") else []
        rows += [i for i in self.data["items"] if i.get("parentItem") == a["key"]]
        return [self.full(i) for i in rows[:100]]           # the real one, too, says nothing about the rest

    def list_collections(self, a):
        def row(c):
            return {"id": c["key"], "name": c["name"], "parent": c.get("parent"),
                    "items": sum(c["key"] in i.get("collections", []) for i in self.data["items"])}
        return [row(c) for c in self.data["collections"][:a.get("limit") or 100]]

    def list_tags(self, a):
        if a.get("collection"):
            raise ValueError("Code: 404. Response: No endpoint found")
        return sorted({t for i in self.data["items"] for t in names(i.get("tags"))})[:100]

    def get_fulltext(self, a):
        for item in self.data["items"]:
            if item.get("fulltext") and item.get("indexed", True) and self.pdf_of(item)["key"] == a["key"]:
                return {"content": item["fulltext"]}
        raise ValueError("Code: 404. Response: Not found")

    def get_notes(self, a):
        rows = [{"key": i["key"], "parentItem": i.get("parentItem", ""), "text": i.get("note", ""), "tags": i.get("tags", [])}
                for i in self.data["items"] if i["itemType"] == "note" and
                a.get("key", i.get("parentItem")) in (i.get("parentItem"), "") and
                (a.get("query") or "").casefold() in i.get("note", "").casefold()]
        return {"count": len(rows), "notes": rows}

    def get_annotations(self, a):
        return {"annotations": self.item(a["key"]).get("annotations", [])}

    def find_by_citation_key(self, a):
        found = {k: [{"key": i["key"], "title": i["title"], "date": i.get("date", ""), "DOI": i.get("DOI", "")}
                     for i in self.data["items"] if i.get("citationKey") == k] for k in a["keys"]}
        return {"found": {k: v for k, v in found.items() if v}, "notFound": [k for k, v in found.items() if not v]}

    def find_duplicates(self, a):
        groups = {}
        for i in self.data["items"]:
            if i["itemType"] not in ("note", "attachment"):
                groups.setdefault((i.get("DOI") or i.get("title", "") + i.get("date", "")[:4]).lower(), []).append(i["key"])
        return {"groups": [g for g in groups.values() if len(g) > 1]}

    def export_bibtex(self, a):
        return {"bibtex": "\n".join(f"@article{{{self.item(k).get('citationKey', k)},\n  title = "
                                    f"{{{self.item(k)['title']}}}\n}}" for k in a["keys"])}

    def search_semantic_scholar(self, a):
        return {"papers": self.data.get("outside", [])}

    def add_by_identifier(self, a):
        known = {r.get("DOI", r.get("ISBN")): r for r in self.data.get("registry", [])}
        records = [known[i] for i in a["identifiers"] if i in known]
        answer = self.add(records, a)
        return self.summary(answer["items"] + [{"identifier": i, "status": "failed", "error": "not found"}
                                               for i in a["identifiers"] if i not in known])

    def import_items(self, a):
        text = a.get("data") or Path(a["file_path"]).read_text(encoding="utf-8")
        if a.get("format") == "csljson":
            rows = json.loads(text)
            rows = rows if isinstance(rows, list) else [rows]
            # Like the real one, "keyword" is lost and nothing says so.
            records = [{"title": r.get("title", ""), "DOI": r.get("DOI", ""), "creators": [
                {"creatorType": "author", "firstName": w.get("given", ""), "lastName": w.get("family", "")}
                for w in r.get("author", [])],
                        "itemType": CSL_TYPES.get(r.get("type"), "journalArticle"),
                        "date": str((r.get("issued", {}).get("date-parts") or [[""]])[0][0])} for r in rows]
        else:
            records = []
            for entry in re.split(r"(?=^\s*@)", text, flags=re.M):
                head = re.match(r"\s*@(\w+)\s*{\s*([^,\s]*)\s*,", entry)
                if head:
                    f = {k.lower(): v for k, v in re.findall(r"(\w+)\s*=\s*[{\"]+([^}\"]*)", entry)}
                    records.append({"title": f.get("title", ""), "date": f.get("year", f.get("date", "")),
                                    "DOI": f.get("doi", ""), "ISBN": f.get("isbn", ""), "creators": f.get("author", ""),
                                    "itemType": BIBTEX_TYPES.get(head[1].lower(), "journalArticle"),
                                    "publicationTitle": f.get("journal", ""), "pages": f.get("pages", "").replace("--", "-"),
                                    "tags": [k.strip() for k in re.split("[,;]", f.get("keywords", "")) if k.strip()],
                                    "citationKey": head[2]})
        return self.add(records, a)

    def list_item_fields(self, a):
        return {"itemType": a["item_type"], "fields": ["title", "date", "extra"], "creatorTypes": ["author"]}

    def create_item(self, a):
        fields = {"itemType": a["item_type"], **(a.get("fields") or {})}    # a type in the fields wins, as in the real one
        made = self.add([{**self.kept(fields["itemType"], fields), **({"creators": a["creators"]} if a.get("creators") else {})}],
                        {**a, "if_exists": "create"})
        return {"created": made["items"][0]["key"], "itemType": a["item_type"]}

    def update_item(self, a):
        item = self.item(a["key"])
        if a["fields"].get("version", item.get("version", 0)) != item.get("version", 0):
            raise ValueError("Code: 412. Response: item version mismatch")
        item.update({**self.kept(item["itemType"], a["fields"]), "version": item.get("version", 0) + 1})
        # A tag keeps its kind, as in the real one: {"tag": ..., "type": 1} is an automatic tag.
        item["tags"] = [t if isinstance(t, dict) and t.get("type") else names([t])[0] for t in item.get("tags", [])]
        self.tidy(item)
        if a["fields"].get("parentItem") and item["itemType"] in ("note", "attachment"):    # the new parent takes its place
            parent = self.item(a["fields"]["parentItem"])
            parent["collections"] = sorted({*parent.get("collections", []), *item.get("collections", [])})
            item["collections"] = []
        for file in self.data["items"]:   # Zotero renames the title of a file when it is the file name
            if file.get("parentItem") == a["key"] and file.get("filename") and file["filename"] == file.get("title") and \
                    set(a["fields"]) - {"tags", "collections", "version"}:
                file["title"] = "PDF"
        return {"updated": a["key"], "fields": sorted(a["fields"])}

    def add_tags(self, a):
        item = self.item(a["key"])
        item["tags"] = [*item.get("tags", []), *(t for t in dict.fromkeys(a["tags"]) if t not in names(item.get("tags")))]
        self.tidy(item)
        return {"updated": a["key"], "tags": names(item["tags"])}

    def create_collection(self, a):
        row = {"key": self.new_key("C"), "name": a["name"]}
        if a.get("parent"):
            row["parent"] = self.collection(a["parent"])
        self.data["collections"].append(row)
        return {"created": row["key"]}

    def set_related(self, a):
        link, unlink = a.get("link") or [], a.get("unlink") or []
        if a["key"] in link + unlink or not link + unlink:
            raise ValueError("An item cannot be related to itself" if link + unlink else "Give items to link or to unlink")
        for others, linked in ((link, True), (unlink, False)):
            for one, two in [pair for other in others for pair in ((a["key"], other), (other, a["key"]))]:
                rows = self.item(one).setdefault("relations", [])
                if (two in rows) != linked:
                    (rows.append if linked else rows.remove)(two)
        return {"key": a["key"], "related": self.item(a["key"])["relations"]}

    def add_to_collection(self, a):
        item = self.item(a["item_key"])
        item["collections"] = sorted({*item.get("collections", []), self.collection(a["collection_key"])})
        return {"updated": item["key"]}

    def remove_from_collection(self, a):
        gone = self.collection(a["collection_key"])
        item = self.item(a["item_key"])
        item["collections"] = [c for c in item.get("collections", []) if c != gone]
        return {"updated": item["key"]}

    def create_note(self, a):
        note = {"key": self.new_key("T"), "itemType": "note", "note": a["content"], "tags": a.get("tags") or [],
                "parentItem": a.get("parent_key", "")}
        self.data["items"].append(note)
        return {"created": note["key"]}

    def update_note(self, a):
        self.item(a["key"])["note"] = a["content"]
        return {"updated": a["key"]}

    def call(self, name, a):
        self.data = json.loads(self.path.read_text(encoding="utf-8"))
        before = self.log.read_text(encoding="utf-8").splitlines() if self.log.exists() else []
        count = sum(json.loads(line)["tool"] == name for line in before) + 1
        fault = next((f["kind"] for f in self.data.get("faults", []) if f["tool"] == name and
                      (f["call"] == count or f["kind"] == "refused" and count > f["call"])), None)
        with self.log.open("a", encoding="utf-8") as log:
            log.write(json.dumps({"tool": name, "args": a, "fault": fault}, ensure_ascii=False) + "\n")
        if fault == "busy":
            return {"error": "Too many requests. Wait a moment and try again."}
        if fault == "refused":
            return {"error": "Daily limit reached. Try again after 00:00 UTC."}
        if fault == "human-edit":
            item = self.item(a.get("key") or a.get("item_key"))
            item["tags"] = [*item.get("tags", []), "added by hand"]
            item["version"] = item.get("version", 0) + 1
            self.save()
        if fault == "half-done":
            self.item(a["key"]).setdefault("relations", []).extend(a.get("link") or [])
            self.save()
            return {"error": "Code: 412. Response: item version mismatch"}
        method = getattr(self, name, None)
        if method is None:
            return {"error": f"{name} is not part of the pretend library"}
        try:
            answer = method(a)
        except (ValueError, KeyError) as error:
            return {"error": str(error)}
        self.save()
        odd = {"outer-error": OuterError, "plain-text": "Something went wrong", "empty": "", "null": None, "list": [answer], "nothing": {}}
        return {"error": "The request timed out."} if fault == "lost-reply" else odd.get(fault, answer)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--library")
    parser.add_argument("--enable-writes", action="store_true")
    parser.add_argument("--official", action="store_true")
    parser.add_argument("--group", help="accepted like the real server; the pretend library stays the same")
    parser.add_argument("--without", nargs="*", default=[])
    args = parser.parse_args()
    library = Library(args.library) if args.library else None
    tools = []
    for cap in PROVIDERS["official" if args.official else "pyzotero"]["capabilities"].values():
        reads = cap["access"] == "read"
        hidden = cap["tool"].startswith("none") or cap["tool"] in args.without
        writes_only = not reads or cap["tool"] == "list_item_fields"
        if hidden or (writes_only and not args.official and not args.enable_writes):
            continue
        # No hints of our own in the description: the real server does not give them.
        tools.append({"name": cap["tool"], "description": cap["tool"],
                      "inputSchema": schema(cap.get("args", "")),
                      **({"annotations": {"readOnlyHint": reads}} if args.official else {})})
    for line in sys.stdin:
        try:
            ask = json.loads(line)
        except ValueError:
            continue
        if "id" not in ask:
            continue
        method, answer = ask.get("method"), {}
        if method == "initialize":
            answer = {"protocolVersion": ask["params"]["protocolVersion"], "capabilities": {"tools": {}},
                      "serverInfo": {"name": "pretend-zotero", "version": "0"}}
        elif method == "tools/list":
            answer = {"tools": tools}
        elif method == "tools/call":
            name = ask["params"]["name"]
            if library is None or name not in {t["name"] for t in tools}:
                result = {"error": f"{name} is not available"}
            else:
                result = library.call(name, ask["params"].get("arguments") or {})
            if result is OuterError:
                print(json.dumps({"jsonrpc": "2.0", "id": ask["id"], "error": {"code": -32603, "message": "it broke"}}), flush=True)
                continue
            answer = {"content": [{"type": "text", "text": result if isinstance(result, str) else
                                   json.dumps(result, ensure_ascii=False)}]}
            lacking = [n for t in tools if t["name"] == name for n in t["inputSchema"]["required"]
                       if n not in (ask["params"].get("arguments") or {})]
            if lacking:  # the real server refuses these in plain text, with only a flag
                answer = {"content": [{"type": "text", "text": f"Error executing tool {name}: {lacking[0]} Field required"}],
                          "isError": True}
        elif method != "ping":
            print(json.dumps({"jsonrpc": "2.0", "id": ask["id"],
                              "error": {"code": -32601, "message": "unknown method"}}), flush=True)
            continue
        print(json.dumps({"jsonrpc": "2.0", "id": ask["id"], "result": answer}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
