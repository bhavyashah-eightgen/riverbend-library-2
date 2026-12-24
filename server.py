"""Riverbend Community Library demo: tiny server-rendered site (stdlib only).
Run: python server.py [port]   (default 8111). GET only; nothing is ever stored."""
import mimetypes, os, re, sys
from html import escape as e
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import data as D

HERE = os.path.dirname(os.path.abspath(__file__))
NAV = [("/", "Dashboard"), ("/titles", "Titles"), ("/members", "Members"), ("/branches", "Branches"),
       ("/titles/new", "Add title"), ("/settings", "Settings"), ("/help", "Help")]


def is_current(href, path):
    if href == "/":
        return path == "/"
    if href == "/titles":
        return path.startswith("/titles") and path != "/titles/new"
    return path == href or path.startswith(href + "/")


def layout(title, body, path):
    links = ""
    for h, t in NAV:
        cur = ' aria-current="page"' if is_current(h, path) else ""
        links += f'<a href="{h}"{cur}>{e(t)}</a>'
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} - Riverbend Community Library</title>
<link rel="stylesheet" href="/static/style.css"></head><body>
<header><span class="brand">Riverbend Community Library</span><nav aria-label="Main">{links}</nav></header>
<main>{body}</main>
<footer>Demo data is synthetic. No data is saved anywhere.</footer>
<script src="/static/app.js"></script></body></html>"""


def table(headers, rows, cls="", empty="No data"):
    if not rows:
        return f'<p class="empty">{e(empty)}</p>'
    th = "".join(f"<th>{e(h)}</th>" for h in headers)
    return f'<table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{"".join(rows)}</tbody></table>'


def tr(cells, attrs=""):
    return f"<tr{attrs}>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>"


def tabs(group, items):
    """items: [(key, label, html)]"""
    bar = "".join(
        f'<button type="button" role="tab" class="tab" data-tab="{k}" aria-selected="{"true" if n == 0 else "false"}">{e(l)}</button>'
        for n, (k, l, _) in enumerate(items))
    panels = "".join(
        f'<section role="tabpanel" class="panel" id="{group}-{k}"{"" if n == 0 else " hidden"}>{h}</section>'
        for n, (k, _, h) in enumerate(items))
    return f'<div class="tabs" data-group="{group}"><div role="tablist" class="tablist">{bar}</div>{panels}</div>'


def opts(xs):
    return "".join(f"<option>{x}</option>" for x in xs)


def page_dashboard():
    due = [tr([e(l["title"]), e(m["name"]), l["due"]]) for m in D.MEMBERS[:12] for l in D.member_loans(m["id"])[:1]][:6]
    ready = [tr([e(D.TITLES[i - 1]["title"]), D.title_holds(i)[0]["member"], D.title_holds(i)[0]["pickup"]])
             for i in range(1, 41) if D.t_has_holds(i)][:6]
    ev = [tr([x["date"], e(x["name"]), x["branch"], str(x["seats"])]) for x in D.EVENTS]
    today = ('<ul class="stats"><li><b>40</b> titles in the catalogue</li><li><b>36</b> registered members</li>'
             '<li><b>4</b> branches</li><li><b>4</b> events coming up</li></ul>'
             '<p>Counts are fixed sample numbers for this demo.</p>')
    body = "<h1>Dashboard</h1>" + tabs("dash", [
        ("today", "Today", today),
        ("loans", "Due soon", "<h2>Loans due soon</h2>" + table(["Title", "Member", "Due"], due)),
        ("holds", "Holds ready", "<h2>Holds ready for pickup</h2>" + table(["Title", "Card", "Pickup branch"], ready)),
        ("events", "Events", "<h2>Upcoming events</h2>" + table(["Date", "Event", "Branch", "Seats"], ev)),
    ])
    return "Dashboard", body


def page_titles():
    rows = [tr([f'<a href="/titles/{t["id"]}">{e(t["title"])}</a>', e(t["author"]), t["category"], str(t["year"]),
                t["branch"], f'{t["copies_available"]} of {t["copies_total"]}'],
               f' data-cat="{t["category"]}" data-branch="{t["branch"]}" data-avail="{1 if t["copies_available"] else 0}"'
               f' data-text="{e((t["title"] + " " + t["author"]).lower())}"') for t in D.TITLES]
    body = f"""<h1>Titles</h1>
<form class="filters" role="search" onsubmit="return false">
<label>Search <input type="search" id="q" placeholder="Title or author"></label>
<label>Category <select id="f-cat"><option value="">All</option>{opts(D.CATEGORIES)}</select></label>
<label>Branch <select id="f-branch"><option value="">All</option>{opts(D.BRANCHES)}</select></label>
<label><input type="checkbox" id="f-avail"> Available now only</label>
<label>Sort by <select id="sort"><option value="0">Title</option><option value="1">Author</option><option value="3">Year</option></select></label>
</form>
<p id="count" aria-live="polite"></p>
<div id="list" data-list>{table(["Title", "Author", "Category", "Year", "Branch", "Copies on shelf"], rows, "sortable")}</div>
<p id="none" class="empty" hidden>No titles match these filters. Clear the search or choose "All".</p>"""
    return "Titles", body


def page_title(i):
    t = D.TITLES[i - 1]
    ov = (f'<dl><dt>Author</dt><dd>{e(t["author"])}</dd><dt>Category</dt><dd>{t["category"]}</dd><dt>Year</dt><dd>{t["year"]}</dd>'
          f'<dt>Pages</dt><dd>{t["pages"]}</dd><dt>Home branch</dt><dd>{t["branch"]}</dd>'
          f'<dt>Copies</dt><dd>{t["copies_available"]} of {t["copies_total"]} on shelf</dd></dl><p>{e(t["summary"])}</p>')
    c = table(["Barcode", "Branch", "Status", "Due"],
              [tr([x["barcode"], x["branch"], x["status"], x["due"] or "-"]) for x in D.title_copies(i)],
              empty="No copies on record for this title.")
    h = table(["Position", "Card", "Placed", "Pickup"],
              [tr([str(x["position"]), x["member"], x["placed"], x["pickup"]]) for x in D.title_holds(i)],
              empty="No holds on this title.")
    r = "".join(f'<blockquote><b>{x["who"]}</b> {x["stars"]}/5<br>{e(x["text"])}</blockquote>'
                for x in D.title_reviews(i)) or '<p class="empty">No reviews yet.</p>'
    hi = table(["Date", "Event", "Branch"], [tr([x["date"], x["event"], x["branch"]]) for x in D.title_history(i)],
               empty="No circulation history recorded.")
    if t["copies_available"] == 0:
        btn = '<button type="button" class="primary" data-open="hold-dialog">Place a hold</button>'
    else:
        btn = ('<button type="button" class="primary" disabled aria-describedby="why">Place a hold</button>'
               '<span id="why" class="hint">A copy is on the shelf, so a hold is not needed.</span>')
    dlg = f"""<dialog id="hold-dialog" aria-labelledby="hd-t"><form method="dialog">
<h2 id="hd-t">Place a hold on "{e(t["title"])}"?</h2><p>You would join the queue at the {t["branch"]} branch. Demo only: nothing is saved.</p>
<button value="cancel">Cancel</button> <button value="ok" class="primary">Confirm hold</button></form></dialog>"""
    body = (f'<p><a href="/titles">&larr; All titles</a></p><h1>{e(t["title"])}</h1>'
            f'<p class="sub">Title {i} &middot; {t["category"]}</p><div class="actions">{btn}</div><div id="toast" role="status"></div>'
            + tabs("title", [("overview", "Overview", ov), ("copies", "Copies", c), ("holds", "Holds", h),
                             ("reviews", "Reviews", r), ("history", "History", hi)]) + dlg)
    return t["title"], body


def page_members():
    rows = [tr([f'<a href="/members/{m["id"]}">{e(m["name"])}</a>', m["card"], m["status"], m["branch"],
                str(m["loans_out"]), "$" + m["fines"]],
               f' data-status="{m["status"]}" data-branch="{m["branch"]}" data-text="{e((m["name"] + " " + m["card"]).lower())}"')
            for m in D.MEMBERS]
    body = f"""<h1>Members</h1>
<form class="filters" role="search" onsubmit="return false">
<label>Search <input type="search" id="q" placeholder="Name or card number"></label>
<label>Status <select id="f-status"><option value="">All</option>{opts(["Active", "Expired", "Suspended"])}</select></label>
<label>Branch <select id="f-branch"><option value="">All</option>{opts(D.BRANCHES)}</select></label>
<label>Sort by <select id="sort"><option value="0">Name</option><option value="1">Card</option><option value="4">Loans out</option></select></label>
</form>
<p id="count" aria-live="polite"></p>
<div id="list" data-list>{table(["Name", "Card", "Status", "Branch", "Loans out", "Fines"], rows, "sortable")}</div>
<p id="none" class="empty" hidden>No members match these filters.</p>"""
    return "Members", body


def page_member(i):
    m = D.MEMBERS[i - 1]
    pr = (f'<dl><dt>Card</dt><dd>{m["card"]}</dd><dt>Status</dt><dd>{m["status"]}</dd>'
          f'<dt>Home branch</dt><dd>{m["branch"]}</dd><dt>Member since</dt><dd>{m["joined"]}</dd></dl>')
    ln = table(["Title", "Due", "Status"],
               [tr([f'<a href="/titles/{x["title_id"]}">{e(x["title"])}</a>', x["due"], x["status"]]) for x in D.member_loans(i)],
               empty="No items on loan.")
    fn = table(["Date", "Reason", "Amount"], [tr([x["date"], x["reason"], "$" + x["amount"]]) for x in D.member_fines(i)],
               empty="No fines. This member owes nothing.")
    nt = "".join(f'<p><b>{x["date"]}</b> {e(x["note"])}</p>' for x in D.member_notes(i)) or '<p class="empty">No front-desk notes.</p>'
    if D.m_has_loans(i):
        renew = '<button type="button" class="primary" data-confirm="Renew all loans for this member? (demo: nothing is saved)">Renew all loans</button>'
    else:
        renew = ('<button type="button" class="primary" disabled aria-describedby="why">Renew all loans</button>'
                 '<span id="why" class="hint">This member has no items on loan.</span>')
    body = (f'<p><a href="/members">&larr; All members</a></p><h1>{e(m["name"])}</h1><p class="sub">Card {m["card"]}</p>'
            f'<div class="actions">{renew}</div><div id="toast" role="status"></div>'
            + tabs("member", [("profile", "Profile", pr), ("loans", "Loans", ln), ("fines", "Fines", fn), ("notes", "Notes", nt)]))
    return m["name"], body


def page_new():
    body = f"""<h1>Add a title</h1><p>Fill in the form to propose a new catalogue entry. Submitting only shows a confirmation; nothing is stored.</p>
<form id="new-title" novalidate>
<label>Title <span class="req">(required)</span><input name="title" required minlength="3"></label><p class="err" data-for="title" hidden>Enter at least 3 characters.</p>
<label>Author <span class="req">(required)</span><input name="author" required></label><p class="err" data-for="author" hidden>Author is required.</p>
<label>ISBN, 13 digits <span class="req">(required)</span><input name="isbn" required inputmode="numeric" pattern="[0-9]{{13}}"></label><p class="err" data-for="isbn" hidden>The ISBN must be exactly 13 digits, no dashes.</p>
<label>Category <span class="req">(required)</span><select name="category" required><option value="">Choose...</option>{opts(D.CATEGORIES)}</select></label><p class="err" data-for="category" hidden>Choose a category.</p>
<label>Branch <select name="branch">{opts(D.BRANCHES)}</select></label>
<label>Copies <input name="copies" type="number" min="1" max="10" value="1"></label>
<fieldset><legend>Formats</legend><label><input type="checkbox" name="fmt" value="print" checked> Print</label>
<label><input type="checkbox" name="fmt" value="large"> Large print</label><label><input type="checkbox" name="fmt" value="audio"> Audiobook</label></fieldset>
<label><input type="checkbox" name="agree" required> I confirm this is a demo entry</label>
<div class="actions"><button type="submit" id="submit" class="primary" disabled aria-describedby="submit-why">Submit title</button>
<span id="submit-why" class="hint">Complete all required fields to enable submit.</span></div>
</form><div id="confirmation" role="status" hidden></div>"""
    return "Add title", body


def page_branches():
    rows = [tr([b["name"], b["hours"], str(b["rooms"]) if b["rooms"] else "None", str(b["titles"])]) for b in D.BRANCH_INFO]
    return "Branches", "<h1>Branches</h1>" + table(["Branch", "Opening hours", "Meeting rooms", "Home titles"], rows)


def page_settings():
    def sw(i, label, on, note):
        chk = " checked" if on else ""
        return f'<li><label class="switch"><input type="checkbox" id="{i}"{chk}> {label}</label><span class="hint">{note}</span></li>'
    body = f"""<h1>Settings</h1><p>Preferences apply to this page only and reset when you reload.</p>
<ul class="toggles">{sw("s-email", "Email me when a hold is ready", True, "Sample preference.")}
{sw("s-large", "Large text", False, "Makes text bigger on this page.")}
{sw("s-compact", "Compact tables", False, "Reduces row spacing.")}
{sw("s-digest", "Weekly digest", False, "Not available for expired cards.")}</ul>
<div class="actions"><button type="button" id="reset" class="danger">Reset to defaults</button></div><div id="toast" role="status"></div>"""
    return "Settings", body


def page_help():
    body = """<h1>Help and about</h1><p>Riverbend Community Library is a fictional library used to demonstrate a staff catalogue tool.</p>
<h2>Finding a title</h2><p>Open Titles, type in the search box, then narrow by category, branch or availability.</p>
<h2>Holds</h2><p>A hold can only be placed when no copy is on the shelf. Otherwise the button is disabled and says why.</p>
<h2>Adding a title</h2><p>The Add title form validates as you type. It never saves anything.</p>
<h2>About this demo</h2><p>All names, cards and numbers are synthetic. Version 1.0.</p>"""
    return "Help", body


def route(path):
    if path in ("/", ""):
        return page_dashboard()
    simple = {"/titles": page_titles, "/titles/new": page_new, "/members": page_members,
              "/branches": page_branches, "/settings": page_settings, "/help": page_help}
    if path in simple:
        return simple[path]()
    m = re.fullmatch(r"/titles/(\d+)", path)
    if m and 1 <= int(m[1]) <= len(D.TITLES):
        return page_title(int(m[1]))
    m = re.fullmatch(r"/members/(\d+)", path)
    if m and 1 <= int(m[1]) <= len(D.MEMBERS):
        return page_member(int(m[1]))
    return None


class H(BaseHTTPRequestHandler):
    def _send(self, code, ctype, body):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        path = self.path.split("?")[0].split("#")[0]
        path = path.rstrip("/") or "/"
        if path.startswith("/static/"):
            root = os.path.join(HERE, "static")
            f = os.path.normpath(os.path.join(HERE, path.lstrip("/")))
            if f.startswith(root + os.sep) and os.path.isfile(f):
                with open(f, "rb") as fh:
                    return self._send(200, mimetypes.guess_type(f)[0] or "application/octet-stream", fh.read())
            return self._send(404, "text/plain", b"Not found")
        if path == "/robots.txt":
            return self._send(200, "text/plain", b"User-agent: *\nAllow: /\n")
        r = route(path)
        if r is None:
            page = layout("Not found", '<h1>Page not found</h1><p>That page does not exist. <a href="/">Go to the dashboard</a>.</p>', path)
            return self._send(404, "text/html; charset=utf-8", page.encode())
        self._send(200, "text/html; charset=utf-8", layout(r[0], r[1], path).encode())

    def do_POST(self):
        self._send(405, "text/plain", b"Read-only demo: nothing can be saved.")

    do_PUT = do_DELETE = do_PATCH = do_POST

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8111
    ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()
