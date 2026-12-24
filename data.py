"""Deterministic synthetic data for the Riverbend Community Library demo.
Everything is derived from the record id: no randomness, no clock."""

CATEGORIES = ["Fiction", "Mystery", "Science", "History", "Cooking", "Children", "Travel", "Biography"]
BRANCHES = ["Central", "Eastside", "Harbor", "Hillcrest"]
ADJ = ["Quiet", "Amber", "Hollow", "Northern", "Paper", "Silver", "Winding", "Distant", "Copper", "Gentle"]
NOUN = ["Orchard", "Lantern", "Harvest", "Signal", "Compass", "Archive", "Meadow", "Garden", "Voyage", "Ledger"]
FIRST = ["Alda", "Brin", "Corwin", "Dessa", "Elio", "Farah", "Goran", "Hedda", "Ivo", "Jessa"]
LAST = ["Marlow", "Quennell", "Tavish", "Oriel", "Penhale", "Strand", "Veyra", "Wexley"]
REVIEWERS = ["Reader A.", "Reader B.", "Reader C.", "Reader D."]
LOAN_STATUS = ["On loan", "Overdue", "Returned"]

def title_record(i):
    cat = CATEGORIES[i % len(CATEGORIES)]
    copies_total = 1 + (i % 4)
    on_shelf = (i * 7) % (copies_total + 1)
    return {
        "id": i,
        "title": f"The {ADJ[i % 10]} {NOUN[(i * 3) % 10]}",
        "author": f"{FIRST[(i * 3) % 10]} {LAST[i % 8]}",
        "category": cat,
        "year": 1990 + (i * 7) % 35,
        "branch": BRANCHES[i % 4],
        "copies_total": copies_total,
        "copies_available": on_shelf,
        "pages": 180 + (i * 37) % 420,
        "summary": f"A fictional {cat.lower()} title used only for this demo. Record {i} of the catalogue.",
    }

TITLES = [title_record(i) for i in range(1, 41)]

# Which tabs have data for which title (documented in README)
def t_has_copies(i): return i % 2 == 1
def t_has_holds(i): return i % 4 in (1, 2)
def t_has_reviews(i): return i % 4 in (0, 1)
def t_has_history(i): return i % 6 < 3

def title_copies(i):
    if not t_has_copies(i): return []
    t = TITLES[i - 1]
    return [{"barcode": f"BC-{i:03d}-{n+1}", "branch": BRANCHES[(i + n) % 4],
             "status": "On shelf" if n < t["copies_available"] else "On loan",
             "due": "" if n < t["copies_available"] else f"2026-12-{(i + n) % 20 + 1:02d}"}
            for n in range(t["copies_total"])]

def title_holds(i):
    if not t_has_holds(i): return []
    return [{"position": n + 1, "member": f"RB-{(i * 3 + n * 5) % 36 + 1:05d}",
             "placed": f"2026-11-{(i + n) % 14 + 1:02d}", "pickup": BRANCHES[(i + n) % 4]}
            for n in range(1 + i % 3)]

def title_reviews(i):
    if not t_has_reviews(i): return []
    return [{"who": REVIEWERS[(i + n) % 4], "stars": 2 + (i + n) % 4,
             "text": f"Review {n+1}: a fixed sample comment for title {i}."} for n in range(1 + i % 3)]

def title_history(i):
    if not t_has_history(i): return []
    return [{"date": f"2026-{(i + n) % 10 + 1:02d}-{(i * 2 + n) % 27 + 1:02d}",
             "event": ["Checked out", "Returned", "Renewed", "Transferred"][(i + n) % 4],
             "branch": BRANCHES[(i + n) % 4]} for n in range(2 + i % 4)]

def member_record(i):
    return {
        "id": i,
        "card": f"RB-{i:05d}",
        "name": f"{FIRST[(i * 7) % 10]} {LAST[(i * 3) % 8]}",
        "status": ["Active", "Active", "Expired", "Suspended"][i % 4] if i % 5 else "Active",
        "branch": BRANCHES[(i * 3) % 4],
        "joined": f"20{15 + i % 10}-{i % 12 + 1:02d}-{i % 27 + 1:02d}",
        "loans_out": (i % 5) if i % 2 == 0 else 0,
        "fines": f"{(i % 7) * 0.75:.2f}" if i % 4 in (0, 3) else "0.00",
    }

MEMBERS = [member_record(i) for i in range(1, 37)]

def m_has_loans(i): return i % 2 == 0
def m_has_fines(i): return i % 4 in (0, 3)
def m_has_notes(i): return i % 4 in (0, 1)

def member_loans(i):
    if not m_has_loans(i): return []
    return [{"title_id": (i + n * 5) % 40 + 1, "title": TITLES[(i + n * 5) % 40]["title"],
             "due": f"2026-11-{(i + n * 3) % 25 + 4:02d}",
             "status": LOAN_STATUS[(i + n) % 3]} for n in range(1 + i % 4)]

def member_fines(i):
    if not m_has_fines(i): return []
    return [{"date": f"2026-10-{(i + n) % 27 + 1:02d}", "reason": ["Late return", "Damaged cover", "Lost item"][(i + n) % 3],
             "amount": f"{0.5 * ((i + n) % 5 + 1):.2f}"} for n in range(1 + i % 2)]

def member_notes(i):
    if not m_has_notes(i): return []
    return [{"date": f"2026-09-{(i + n) % 27 + 1:02d}", "note": f"Front-desk note {n+1} for card RB-{i:05d} (sample text)."}
            for n in range(1 + i % 2)]

EVENTS = [
    {"date": "2026-11-18", "name": "Toddler story hour", "branch": "Eastside", "seats": 20},
    {"date": "2026-11-20", "name": "Local history talk", "branch": "Central", "seats": 45},
    {"date": "2026-11-24", "name": "Seed library swap", "branch": "Hillcrest", "seats": 30},
    {"date": "2026-12-02", "name": "Teen coding club", "branch": "Harbor", "seats": 15},
]
BRANCH_INFO = [
    {"name": "Central", "hours": "Mon-Sat 09:00-18:00", "rooms": 3, "titles": 10},
    {"name": "Eastside", "hours": "Tue-Sat 10:00-17:00", "rooms": 1, "titles": 10},
    {"name": "Harbor", "hours": "Mon-Fri 12:00-20:00", "rooms": 2, "titles": 10},
    {"name": "Hillcrest", "hours": "Wed-Sun 10:00-16:00", "rooms": 0, "titles": 10},
]
