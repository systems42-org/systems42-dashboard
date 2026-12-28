"""The wiki the requirements map is tested with (FR-047). Not a test itself.

    FR-001 epic              FR-006 kite        FR-030 epic       FR-032 sea, implemented
      FR-002 feature           FR-007 sea         FR-031 story,     FR-033 story
        FR-003 story, impl.    FR-008 story         implemented
        FR-004 story
        FR-008 story         without parent or children: FR-009, FR-017, FR-021
      FR-005 feature
      FR-010 story, impl.    FR-021 names a deprecated parent
"""
import use_case_fixture as fixture
from use_case_fixture import page


def fr(id_, title, level, parent=(), stereotype="agile", **fields):
    status = fields.pop("status", "draft")
    return page(id_, title, status, stereotype=stereotype, level=level, parent=[f"[[{p}]]" for p in parent], **fields)


def release(id_, title, date, *targets, kind="release"):
    return page(id_, title, kind=kind, **{"target-date": date, "targets": [
        {"to": f"[[{to}]]", **({"slice": part} if part else {})} for to, part in targets]})


REQUIREMENTS = [
    fr("FR-001", "Lend books", "epic", priority="Must", order=1, goal=["[[GOAL-002]]"], lane="backbone"),
    fr("FR-002", "Check out", "feature", ["FR-001"], priority="Should", order=2),
    fr("FR-003", "Scan a book", "story", ["FR-002"], priority="Must", order=3, delivery="implemented",
       **{"implemented-by": ["[[BB-001]]"]}),
    fr("FR-004", "Print a receipt", "story", ["FR-002"], priority="Should", order=4, status="accepted",
       goal=["[[GOAL-002]]"]),
    fr("FR-005", "Remind readers", "feature", ["FR-001"], priority="Must", order=5),
    fr("FR-006", "Run the library", "kite", stereotype="use-case", priority="Should", order=6),
    fr("FR-007", "Borrow a book", "sea", ["FR-006"], stereotype="use-case", priority="Must", order=7, status="review",
       delivery="partial"),
    fr("FR-008", "Pay a fee", "story", ["FR-002", "FR-006"], priority="must", order=8),
    fr("FR-009", "Answer in a second", "requirement", stereotype="ears", priority="Could"),
    fr("FR-010", "Show the opening hours", "story", ["FR-001"], priority="Could", order=10, delivery="implemented"),
    fr("FR-017", "Keep a log", "requirement", stereotype="prose"),
    fr("FR-020", "Old epic", "epic", status="deprecated"),
    fr("FR-021", "Left over", "story", ["FR-020"], priority="Won't"),
    fr("FR-030", "Open an account", "epic", priority="Could", order=30),
    fr("FR-031", "Register", "story", ["FR-030"], order=31, delivery="implemented"),
    fr("FR-032", "Return a book", "sea", stereotype="use-case", order=32, delivery="implemented"),
    fr("FR-033", "Return at night", "story", ["FR-032"], order=33)]
RELEASES = [
    release("RDM-001", "Spring", "2027-Q2", ("FR-003", ""), ("FR-007", "main")),
    release("RDM-002", "Autumn", "2027-10", ("FR-004", ""), ("FR-007", "1a")),
    release("RDM-003", "Later", None),
    release("RDM-004", "Fair", "2027-05", ("FR-005", ""), kind="deliverable")]
OTHERS = [page("GOAL-001", "Vision", stereotype="vision"), page("GOAL-002", "Shorter queues", stereotype="objective"),
          page("BB-001", "Desk"), page("BB-002", "Store")]
LIBRARY = OTHERS + REQUIREMENTS + RELEASES


def make_repo(pages=LIBRARY, version="11"):
    repo = fixture.make_repo(pages)
    fixture.set_version(repo, version)
    return repo
