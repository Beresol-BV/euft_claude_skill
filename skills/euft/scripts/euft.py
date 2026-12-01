#!/usr/bin/env python3
"""Read-only helper for the EU Funding & Tenders Portal public search API (no login, no key, standard library only).
Part of the /euft skill: https://github.com/Beresol-BV/euft_claude_skill (MIT). Unofficial; not affiliated with the
European Commission.

Usage (run with python3 -I):
  euft.py org PIC [PIC ...]              public record of an organisation: name, city, registration,
                                         VAT, keywords, partner-search offers, validation status, gaps
  euft.py topic ID [ID ...]              topic status, deadline, ccm2Id, lowercase link, announcements link
  euft.py search WORDS [--all]           open and forthcoming topics, most relevant first; quote phrases
                                         (\"public administration\" \"artificial intelligence\"); --all: any status
  euft.py announcements ID [ID ...] [--out FILE.json]
                                         partner-search announcements published for the topics, with the
                                         organisation names and any e-mail written in the text
  euft.py offers PIC                     the partner-search offers an organisation has published

The API wants the multipart parts sent as JSON *files*
(`query`, `languages`, `sort`), otherwise it answers "internal error". apiKey SEDIA = calls and
topics; SEDIA_PERSON = organisations, people and partner-search announcements.
Nothing here writes to the Portal: publishing and editing happen in the user's logged-in browser.
"""
import json, re, sys, urllib.parse, urllib.request, uuid

API = "https://api.tech.ec.europa.eu/search-api/prod/rest/search"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"
PORTAL = "https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen"
STATUS = {"31094501": "forthcoming", "31094502": "open", "31094503": "closed"}
VALIDATION = {"31042521": "Declared (not validated)"}
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def call(api_key, query=None, text="***", page=1, size=100, sort=None):
    """POST one search page; every part is sent as an application/json file, as the portal does."""
    b = uuid.uuid4().hex
    parts = [("languages", ["en"])]
    if query is not None:
        parts.append(("query", query))
    if sort is not None:
        parts.append(("sort", sort))
    body = b"".join(
        (f'--{b}\r\nContent-Disposition: form-data; name="{n}"; filename="{n}.json"\r\n'
         f"Content-Type: application/json\r\n\r\n{json.dumps(v)}\r\n").encode() for n, v in parts) + f"--{b}--\r\n".encode()
    url = f"{API}?apiKey={api_key}&text={urllib.parse.quote(text)}&pageSize={size}&pageNumber={page}"
    req = urllib.request.Request(url, data=body, method="POST",
                                 headers={"User-Agent": UA, "Content-Type": f"multipart/form-data; boundary={b}"})
    return json.load(urllib.request.urlopen(req, timeout=60))


def all_pages(api_key, query, sort=None, text="***", limit=2000):
    out, page = [], 1
    while len(out) < limit:
        d = call(api_key, query, text=text, page=page, sort=sort)
        rs = d.get("results", [])
        out += rs
        if len(rs) < 100:
            break
        page += 1
    return out


def g(m, k):
    v = m.get(k)
    return (v[0] if isinstance(v, list) and v else v) or ""


def topic_url(tid):
    return f"{PORTAL}/opportunities/topic-details/{tid.lower()}"  # uppercase ids redirect to "Page not found"


def org(pics):
    q = {"bool": {"must": [{"terms": {"type": ["ORGANISATION"]}}, {"terms": {"pic": pics}}]}}
    rs = call("SEDIA_PERSON", q, size=len(pics) + 5).get("results", [])
    if not rs:
        print("no public record for", pics, "(a PIC is 9 digits; 123456789012-34 is a Transparency Register ID)")
    for r in rs:
        m = r["metadata"]
        kw = m.get("keywords") or []
        print(f"\n{g(m, 'name')}  PIC {g(m, 'pic')}")
        print(f"  city {g(m, 'city')} | country code {g(m, 'country')} | registration {g(m, 'registrationNum') or '-'} | VAT {g(m, 'vat') or '-'}")
        print(f"  validation {VALIDATION.get(g(m, 'validationStatus'), g(m, 'validationStatus'))} | EU projects {g(m, 'noOfProjects') or 0}"
              f" | partner search enabled {g(m, 'partnerSearchEnabled')} | last modified {g(m, 'lastModified')[:10]}")
        print(f"  keywords ({len(kw)}): {'; '.join(kw) or '-'}")
        print(f"  partner-search offers: {g(m, 'noOfPartnerSearch') or 0} {m.get('topics') or ''}")
        print(f"  public profile: {PORTAL}/how-to-participate/org-details/{g(m, 'pic')}")
        gaps = [x for x, bad in [("no VAT in the public record", not g(m, "vat")),
                                 ("no registration number", not g(m, "registrationNum")),
                                 ("no keywords", not kw), ("no partner-search offer", g(m, "hasPartnerSearch") != "true")] if bad]
        print("  gaps seen from outside:", "; ".join(gaps) or "none",
              "(the description is not exposed by the API: check it on the profile page)")


def topic(ids):
    for t in ids:
        rs = call("SEDIA", {"bool": {"must": [{"terms": {"identifier": [t]}}]}}, size=5).get("results", [])
        rs = [r for r in rs if g(r["metadata"], "identifier").lower() == t.lower()] or rs
        if not rs:
            print(f"{t}: not found"); continue
        m = rs[0]["metadata"]
        cid = g(m, "ccm2Id")
        print(f"{g(m, 'identifier')} | {STATUS.get(g(m, 'status'), g(m, 'status'))} | deadline {g(m, 'deadlineDate')[:10] or '-'} | ccm2Id {cid}")
        print(f"  {g(m, 'title') or rs[0].get('summary', '')}")
        print(f"  topic: {topic_url(g(m, 'identifier'))}")
        if cid:
            print(f"  partner-search announcements (Add an offer here): {PORTAL}/how-to-participate/topic-announcements/{cid}")


def search(words, any_status=False):
    """Relevance order (no sort part). Quote phrases: '"public administration" "artificial intelligence"'.
    The index keeps stale 2022-2025 topics marked open or forthcoming: anything past its deadline is dropped."""
    import datetime
    today = datetime.date.today().isoformat()
    must = [{"terms": {"type": ["1", "2", "8"]}}]
    if not any_status:
        must.append({"terms": {"status": ["31094501", "31094502"]}})
    rs = all_pages("SEDIA", {"bool": {"must": must}}, text=words, limit=300)
    seen, stale = set(), 0
    for r in rs:
        m = r["metadata"]; tid = g(m, "identifier"); dl = g(m, "deadlineDate")[:10]
        if not tid or tid in seen:
            continue
        seen.add(tid)
        if dl and dl < today and not any_status:
            stale += 1; continue
        print(f"{STATUS.get(g(m, 'status'), g(m, 'status')):11} {dl or '-':10} {tid} | {(g(m, 'title') or r.get('summary') or '')[:90]}")
    print(f"\n{len(seen) - stale} live topics for {words!r} ({stale} stale entries dropped), most relevant first."
          " Check fit on the topic page, then `euft.py topic ID` for the offer link.")


def names(pics):
    out = {}
    pics = sorted(p for p in pics if p)
    for i in range(0, len(pics), 100):
        q = {"bool": {"must": [{"terms": {"type": ["ORGANISATION", "PERSON"]}}, {"terms": {"pic": pics[i:i + 100]}}]}}
        for r in call("SEDIA_PERSON", q).get("results", []):
            m = r["metadata"]
            out[g(m, "pic")] = {"name": g(m, "name") or r.get("summary"), "city": g(m, "city"), "projects": g(m, "noOfProjects")}
    return out


def announcements(ids, out=None):
    q = {"bool": {"must": [{"terms": {"type": ["ANNOUNCEMENT"]}}, {"terms": {"topics": ids}}]}}
    rows = {}
    for r in all_pages("SEDIA_PERSON", q, sort={"field": "es_SortDate", "order": "DESC"}):
        m = r["metadata"]
        rows[r["reference"]] = {"ref": r["reference"], "pic": g(m, "pic"), "topics": m.get("topics") or [],
                                "expertise": g(m, "expertise"), "type": g(m, "announcementType"),
                                "country": g(m, "country"), "date": g(m, "requestedDate")[:10],
                                "summary": g(m, "announcementSummary")}
    R = list(rows.values())
    orgs = names({x["pic"] for x in R})
    for x in R:
        x.update(orgs.get(x["pic"], {}))
        x["emails"] = sorted({e.rstrip(".").lower() for e in EMAIL.findall(x["summary"])})
    from collections import Counter
    print(f"{len(R)} announcements, {len({x['pic'] for x in R})} organisations, {sum(1 for x in R if x['emails'])} with an e-mail in the text")
    print("expertise:", dict(Counter(x["expertise"] for x in R)), "| type:", dict(Counter(x["type"] for x in R)))
    print("Most announcements are offers from organisations that also want to join, not lead: coordinators are the better contacts.")
    if out:
        json.dump(R, open(out, "w"), ensure_ascii=False, indent=1)
        print("written", out)
    else:
        for x in R[:40]:
            print(f"- {x.get('name', x['pic'])} ({x.get('city', '')}) {x['date']} {x['expertise']} {x['topics'][:2]} {x['emails']}")


def offers(pic):
    q = {"bool": {"must": [{"terms": {"type": ["ANNOUNCEMENT"]}}, {"terms": {"pic": [pic]}}]}}
    R = all_pages("SEDIA_PERSON", q)
    for r in R:
        m = r["metadata"]
        print(f"- {g(m, 'requestedDate')[:10]} {g(m, 'expertise')} {m.get('topics')}\n  {g(m, 'announcementSummary')[:500]}")
    print(f"{len(R)} published offers/requests for PIC {pic}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    cmd, rest = a[0], a[1:]
    if cmd == "org":
        org(rest)
    elif cmd == "topic":
        topic(rest)
    elif cmd == "search":
        search(" ".join(w for w in rest if w != "--all"), "--all" in rest)
    elif cmd == "announcements":
        out = rest[rest.index("--out") + 1] if "--out" in rest else None
        announcements([t for t in rest if t != "--out" and t != out], out)
    elif cmd == "offers":
        offers(rest[0])
    else:
        sys.exit(__doc__)
