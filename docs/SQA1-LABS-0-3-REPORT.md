# SQA1 Labs 0 to 3: Quality Assurance Report

**Application:** Ada Events, bookings feature (draft commit `4d1b70f`, Jordan Lee, generated with an AI assistant)
**Repository:** https://github.com/wilbursummerson/SQA1-labs-26-27
**Labs covered:** 0 (setup), 1 (inspection and defect reporting), 2 (testing and regression tests), 3 (test effectiveness)
**Date:** 1 December 2026

---

## Contents

1. [Summary](#1-summary)
2. [Requirements under test](#2-requirements-under-test)
3. [Lab 0: Set up and explore](#3-lab-0-set-up-and-explore)
4. [Lab 1: Inspection and defect reporting](#4-lab-1-inspection-and-defect-reporting)
5. [Lab 2: Testing and regression tests](#5-lab-2-testing-and-regression-tests)
6. [Lab 3: Test effectiveness](#6-lab-3-test-effectiveness)
7. [Results: coverage and mutation score](#7-results-coverage-and-mutation-score)
8. [Traceability](#8-traceability)
9. [Git history](#9-git-history)
10. [Test inventory](#10-test-inventory)
11. [Open items and risks](#11-open-items-and-risks)
12. [How to apply this to Assignment 1](#12-how-to-apply-this-to-assignment-1)
13. [Appendix A: defect confirmation script](#appendix-a-defect-confirmation-script)
14. [Appendix B: glossary](#appendix-b-glossary)

---

## 1. Summary

The bookings feature passed all 11 of its original tests, yet inspection found **8 defects** across 6 of the 7 requirements, including 3 security flaws. Every defect was reproduced before it was reported.

| Measure | Start | End |
|---|---|---|
| Defects logged | 0 | 8 (issues #1 to #8) |
| Defects fixed and closed | 0 | 3 (#1, #2, #3) |
| Tests | 11 | 26 |
| Line coverage, whole app | 89% | 90% |
| Mutation score, booking rules | 6 of 16 (37.5%) | 16 of 16 (100%) |
| Pull requests merged | 0 | 4 (#9, #10, #11, #12) |

**Main lesson:** coverage hardly changed (89% to 90%), but the mutation score went from 37.5% to 100%. Coverage shows which lines ran. It does not show whether the tests would notice if those lines were wrong.

---

## 2. Requirements under test

| ID | Requirement |
|---|---|
| R1 | A logged-in user can book between 1 and 4 places at an upcoming event. |
| R2 | Bookings must never exceed the event's capacity. |
| R3 | A user can hold only one booking per event. |
| R4 | Events that have already started cannot be booked. |
| R5 | Users can view, filter and cancel **their own** bookings only. |
| R6 | The organiser can see the attendee list, including any notes. |
| R7 | The event page shows the correct number of places left. |

---

## 3. Lab 0: Set up and explore

### Commands

```bash
gh auth status                                         # confirm GitHub CLI is logged in
gh repo fork Ada-Apprenticeships/SQA1-labs-26-27 --clone
cd SQA1-labs-26-27
uv sync                                                # install exact dependency versions
uv run flask --app run init-db                         # drop and recreate tables
uv run flask --app run seed                            # 3 users, 6 events
uv run pytest                                          # 11 passed
uv run flask --app run run --debug                     # try the app (Ctrl+C to stop)
git log --oneline --author="Jordan Lee"                # 4d1b70f Add event bookings (draft...)
git show --stat 4d1b70f                                # files the draft touched
git show 4d1b70f -- app/bookings.py                    # the draft code itself
```

### Why each step matters

- **Forking** gives you your own GitHub copy, where your issues and pull requests live.
- **`uv sync`** installs the versions pinned in `uv.lock`, so the app behaves the same for everyone.
- **`init-db` and `seed`** give a known starting state. Seed users: `alice`, `bob`, `carol`, all with password `password123`. Alice organises every event.
- **Running the tests first** sets a baseline. All 11 passed, but that did not mean the feature worked (see Lab 1).
- **Reading the history** shows exactly what the inherited change touched. The draft is not the latest commit, because later commits added the labs and updated a dependency. Always find the commit you care about rather than assuming it is `HEAD`.

### Scope of inspection: files changed by `4d1b70f`

| File | Lines changed |
|---|---|
| `app/__init__.py` | 3 |
| `app/bookings.py` | 64 (new) |
| `app/models.py` | 13 |
| `app/templates/base.html` | 1 |
| `app/templates/event.html` | 24 |
| `app/templates/my_bookings.html` | 21 (new) |
| `pyproject.toml` | 1 |
| `requirements.txt` | 1 |
| `tests/test_bookings.py` | 28 (new) |
| `uv.lock` | 11 |

### Seed data used in reproduction steps

| Event id | Title | Starts | Capacity |
|---|---|---|---|
| 1 | Intro to Pytest | +3 days | 20 |
| 2 | Secure Coding Clinic | +5 days | 12 |
| 3 | Accessibility Walkthrough | +7 days | 30 |
| 4 | CI Pipelines Q&A | +10 days | 4 |
| 5 | Code Review Dojo | +14 days | 8 |
| 6 | Last Month's Retro | -30 days | 10 |

---

## 4. Lab 1: Inspection and defect reporting

### 4.1 Preparation

1. **Enable Issues.** GitHub turns Issues off on forks. Enabled with `gh repo edit --enable-issues`.
2. **Point `gh` at the fork.** `gh repo set-default wilbursummerson/SQA1-labs-26-27`, otherwise `gh issue create` and `gh pr create` can target the original Ada repository.
3. **Add templates** to `main` (commit `cafbe3b`):
   - `.github/ISSUE_TEMPLATE/defect.md`: Summary, Steps to reproduce, Expected, Actual, Severity, ISO/IEC 25010 characteristic, Requirement, Evidence. Applies the `defect` label.
   - `.github/pull_request_template.md`: What this changes (`Fixes #`), How I tested it, AI assistance.

   *Why:* consistent reports are easier to act on and compare. GitHub only reads templates from the default branch.
4. **Create labels:** `defect`, `priority: high`, `priority: medium`, `priority: low`.

### 4.2 Inspection checklist applied

`app/bookings.py`, `app/templates/event.html` and `app/templates/my_bookings.html` were read line by line against R1 to R7.

| Area | Question | Finding |
|---|---|---|
| Requirements | Is every requirement implemented? | R3 and R4 have no code at all. |
| Boundaries | 0, 1, max, max + 1, exactly full? | `remaining + 1` lets a booking go one over capacity. No lower bound on party size. |
| Input | Missing, empty, negative, not a number? | `int(...)` on raw form input crashes on `abc`. Negative numbers accepted. |
| Authorisation | Can a user act on someone else's data? | `cancel()` never checks the booking owner. |
| Injection | `text(`, f-strings, `\|safe`? | f-string SQL in `mine()`. `\|safe` on notes in `event.html`. |
| Consistency | Same rule calculated twice? | Places left: template counts bookings, route sums party sizes. |
| Errors | Could anything cause a 500? | Non-numeric party size. |
| Maintainability | Readable? Doing too much? | Business rules are buried inside the Flask route (addressed in Lab 3). |

### 4.3 Confirmation

A suspicion is not a defect until it is reproduced. Each one was tested against a fresh in-memory database with the Flask test client (script in [Appendix A](#appendix-a-defect-confirmation-script)). Output:

```text
R2 overbooking: capacity 4, booked 5
R3 duplicate: bob's bookings on Big = 2
R4 past event: bookings on Past = 1
R1 non-numeric party_size: status 500
R1 negative party_size accepted: True
R7 places left shown: <p class="meta">Places left: 47 of 50</p> | true remaining: 51
R5 carol cancelled bob's booking: True
R5 SQL injection: carol's filter shows bob's events: True
R6 XSS: raw script tag in organiser page: True
```

Note: in testing mode Flask re-raises errors instead of returning a 500. Setting `PROPAGATE_EXCEPTIONS` to `False` in the test config shows the real status code.

### 4.4 Defects logged

Each issue uses the defect template, was created with `gh issue create --body-file ... --label defect --label "priority: ..."`, and contains full reproduction steps on the issue page.

| # | Title | Severity | ISO/IEC 25010 | Req | Priority |
|---|---|---|---|---|---|
| [#1](https://github.com/wilbursummerson/SQA1-labs-26-27/issues/1) | Bookings can exceed event capacity by one place | High | Functional correctness | R2 | high |
| [#2](https://github.com/wilbursummerson/SQA1-labs-26-27/issues/2) | A user can make more than one booking for the same event | Medium | Functional completeness | R3 | medium |
| [#3](https://github.com/wilbursummerson/SQA1-labs-26-27/issues/3) | Events that have already started can still be booked | Medium | Functional completeness | R4 | medium |
| [#4](https://github.com/wilbursummerson/SQA1-labs-26-27/issues/4) | Any user can cancel another user's booking | High | Security (integrity); OWASP A01 | R5 | high |
| [#5](https://github.com/wilbursummerson/SQA1-labs-26-27/issues/5) | SQL injection in the My bookings filter leaks other users' bookings | High | Security (confidentiality); OWASP A05 | R5 | high |
| [#6](https://github.com/wilbursummerson/SQA1-labs-26-27/issues/6) | Booking notes are rendered unescaped (stored XSS) on the attendee list | High | Security; OWASP A05 | R6 | high |
| [#7](https://github.com/wilbursummerson/SQA1-labs-26-27/issues/7) | Non-numeric party size causes a 500 error; zero and negative sizes are accepted | Medium | Reliability (fault tolerance) | R1 | medium |
| [#8](https://github.com/wilbursummerson/SQA1-labs-26-27/issues/8) | Places left counts bookings instead of places booked | Medium | Functional correctness | R7 | medium |

### 4.5 Root causes

| # | Location | Code | Cause |
|---|---|---|---|
| 1 | `app/bookings.py`, `book()` | `if party_size > remaining + 1:` | Off-by-one in the capacity check. |
| 2 | `app/bookings.py`, `book()` | (missing) | No check for an existing booking by the same user. |
| 3 | `app/bookings.py`, `book()` | (missing) | No check of `event.starts_at`. Past events are only hidden from the list, not blocked. |
| 4 | `app/bookings.py`, `cancel()` | `booking = db.get_or_404(Booking, booking_id)` then delete | No ownership check (insecure direct object reference). |
| 5 | `app/bookings.py`, `mine()` | `f"... LIKE '%{q}%'"` inside `text(sql)` | User input concatenated into SQL. |
| 6 | `app/templates/event.html` | `{{ b.note\|safe }}` | Autoescaping turned off for user input. |
| 7 | `app/bookings.py`, `book()` | `int(request.form.get("party_size", 1))` | Unchecked conversion, and only the upper limit is validated. |
| 8 | `app/templates/event.html` | `event.capacity - event.bookings\|length` | Counts bookings, not places. Disagrees with the route. |

### 4.6 Prioritisation

Priority = impact (worst outcome) x likelihood (how easily it happens).

| Priority | Issues | Reasoning |
|---|---|---|
| high | #1, #4, #5, #6 | #1 happens every time the last place goes and overfills a real room. #4, #5 and #6 are security flaws: data loss, data leak and session hijack, each reachable by any logged-in user. |
| medium | #2, #3, #7, #8 | Real faults with lower impact or that need deliberate action (bypassing the HTML form limits, using an old link). #8 is wrong on every multi-place booking but only misleads; the server still enforces capacity. |

---

## 5. Lab 2: Testing and regression tests

### 5.1 The cycle

```bash
git switch main && git pull
git switch -c fix/<name>
# write a test that FAILS because of the defect
uv run pytest tests/test_bookings.py
git add tests/test_bookings.py
git commit -m "Add failing test for <x> (#n)"
# smallest change that makes it pass
uv run pytest                                  # full suite
git add app/bookings.py
git commit -m "<what the fix does> (fixes #n)"
git push -u origin fix/<name>
gh pr create --base main                       # fill in the PR template
gh pr merge --merge --delete-branch            # issue #n closes automatically
```

### 5.2 Why each part matters

| Step | Reason |
|---|---|
| Branch per defect | Each change can be reviewed, tested and reverted on its own. |
| Test before fix | A test that fails first proves it can detect the defect. A test written after might pass either way. |
| Commit the test alone | The history becomes evidence that the test came first. |
| Boundary values | Defects cluster at limits. Test just inside and just outside. |
| Smallest fix | Less to review and less chance of side effects. |
| Full suite after the fix | Catches anything else the fix broke. |
| `fixes #n` | Links commit, PR and issue, and closes the issue on merge. |
| Merge commit (not squash) | Keeps the separate "failing test" and "fix" commits visible in `main`. |
| Never delete the test | It stays as a regression test, so the defect cannot quietly come back. |

### 5.3 Fix 1: overbooking (#1, R2), PR [#9](https://github.com/wilbursummerson/SQA1-labs-26-27/pull/9)

**Test** (commit `a7fc39b`), on the fixture event with capacity 5:

```python
@pytest.mark.parametrize("second_party, expected_total", [
    (1, 5),  # carol books 1: 4 + 1 = 5 fills the event, so allowed
    (2, 4),  # carol books 2: 4 + 2 = 6 is too many, so rejected; total stays at 4
])
def test_bookings_cannot_exceed_capacity(client, alice, bob, event, second_party, expected_total):
    login(client, "bob")
    client.post(f"/events/{event.id}/book", data={"party_size": "4"})
    make_user("carol")
    login(client, "carol")
    client.post(f"/events/{event.id}/book", data={"party_size": str(second_party)})
    assert sum(b.party_size for b in Booking.query.all()) == expected_total
```

Before the fix: `[2-4]` **failed** (6 places booked), `[1-5]` passed. A second user is used so the test is only about capacity, not the one-booking rule.

**Fix** (commit `6634697`):

```diff
-    if party_size > remaining + 1:
+    if party_size > remaining:
```

After: 13 passed.

### 5.4 Fix 2: one booking per user (#2, R3), PR [#10](https://github.com/wilbursummerson/SQA1-labs-26-27/pull/10)

**Test** (commit `4c5261b`):

```python
def test_user_can_hold_only_one_booking_per_event(client, alice, bob, event):
    login(client, "bob")
    client.post(f"/events/{event.id}/book", data={"party_size": "1"})
    client.post(f"/events/{event.id}/book", data={"party_size": "1"})
    bookings = Booking.query.filter_by(user_id=bob.id, event_id=event.id).all()
    assert [b.party_size for b in bookings] == [1]
```

Before the fix: **failed** (bob had `[1, 1]`).

**Fix** (commit `7fd0603`):

```python
    if Booking.query.filter_by(event_id=event.id, user_id=g.user.id).first():
        flash("You already have a booking for this event.")
        return redirect(url_for("events.view", event_id=event_id))
```

After: 14 passed.

### 5.5 Fix 3: no booking once started (#3, R4), PR [#11](https://github.com/wilbursummerson/SQA1-labs-26-27/pull/11)

**Test** (commit `c1f12fe`), either side of the start time:

```python
@pytest.mark.parametrize("minutes_from_now, expected_bookings", [
    (1, 1),   # starts in a minute: still upcoming, so allowed
    (-1, 0),  # started a minute ago: rejected
])
def test_events_that_have_started_cannot_be_booked(client, alice, bob, minutes_from_now,
                                                    expected_bookings):
    starting = Event(title="Starting Soon", description="x", location="y",
                     starts_at=utcnow() + timedelta(minutes=minutes_from_now),
                     capacity=5, organiser=alice)
    db.session.add(starting)
    db.session.commit()
    login(client, "bob")
    client.post(f"/events/{starting.id}/book", data={"party_size": "1"})
    assert Booking.query.filter_by(event_id=starting.id).count() == expected_bookings
```

Before the fix: `[-1-0]` **failed**.

**Fix** (commit `2b7f934`):

```python
    if event.starts_at <= utcnow():
        flash("Sorry, this event has already started.")
        return redirect(url_for("events.view", event_id=event_id))
```

`utcnow()` in `app/models.py` returns a naive UTC datetime, matching how SQLite stores `starts_at`, so the comparison is safe. After: 16 passed.

---

## 6. Lab 3: Test effectiveness

### 6.1 Coverage before

```bash
git switch -c test/effectiveness
uv add --dev pytest-cov
uv run pytest --cov=app --cov-report=term-missing
```

```text
Name                Stmts   Miss  Cover   Missing
-------------------------------------------------
app/__init__.py        16      0   100%
app/auth.py            51      5    90%   24, 36, 40, 67-68
app/bookings.py        50      2    96%   25-26
app/cli.py             24     15    38%   14-16, 21-41
app/config.py           5      0   100%
app/events.py          12      0   100%
app/extensions.py       4      0   100%
app/models.py          32      0   100%
-------------------------------------------------
TOTAL                 194     22    89%
```

`app/bookings.py` was at 96% while five known defects (#4 to #8) were still in it.

### 6.2 Refactor: extract the rules

mutmut cannot mutate decorated functions, so the rules inside the `book()` route were invisible to it. Business rules mixed into web handlers are also harder to test. They were moved into plain functions in `app/booking_rules.py`:

```python
MAX_PARTY = 4

def places_remaining(capacity, party_sizes):
    return capacity - sum(party_sizes)

def booking_error(capacity, party_sizes, party_size, max_party=MAX_PARTY):
    if party_size < 1:
        return "Please book at least one place."
    if party_size > max_party:
        return f"You can book at most {max_party} places."
    if party_size > places_remaining(capacity, party_sizes):
        return "Sorry, there are not enough places left."
    return None
```

`book()` now reads `party_size` with `request.form.get("party_size", type=int)` (returns `None` instead of crashing) and calls `booking_error`. The R3 and R4 checks from Lab 2 were carried over. All 16 tests still passed.

### 6.3 Thin tests and mutation testing

The three starter tests (`test_places_remaining`, `test_valid_booking_has_no_error`, `test_full_event_is_rejected`) gave `booking_rules.py` **82% coverage**.

Configuration added to `pyproject.toml`:

```toml
[tool.mutmut]
source_paths = ["app/"]
only_mutate = ["app/booking_rules.py"]
pytest_add_cli_args_test_selection = ["tests/test_booking_rules.py"]
```

```bash
uv add --dev mutmut
rm -rf mutants          # always, before each run
uv run mutmut run
uv run mutmut results
uv run mutmut show app.booking_rules.x_booking_error__mutmut_1
```

**Result: 6 of 16 killed, 10 survived.**

### 6.4 All 16 mutants

| Mutant | Change | Thin tests | Killed by (final suite) |
|---|---|---|---|
| `booking_error` 1 | `party_size < 1` to `<= 1` | survived | `test_party_size_of_one_is_allowed` |
| `booking_error` 2 | `party_size < 1` to `< 2` | survived | `test_party_size_of_one_is_allowed` |
| `booking_error` 3 | message wrapped in `XX` | survived | `test_party_size_of_zero_is_rejected_with_exact_message` |
| `booking_error` 4 | message lower-cased | survived | `test_party_size_of_zero_is_rejected_with_exact_message` |
| `booking_error` 5 | message upper-cased | survived | `test_party_size_of_zero_is_rejected_with_exact_message` |
| `booking_error` 6 | `> max_party` to `>= max_party` | survived | `test_party_size_at_maximum_is_allowed` |
| `booking_error` 7 | `> remaining` to `>= remaining` | survived | `test_booking_that_exactly_fills_the_event_is_allowed` |
| `booking_error` 8 | `places_remaining(None, ...)` | killed | `test_full_event_is_rejected` (crashes) |
| `booking_error` 9 | `places_remaining(capacity, None)` | killed | (crashes) |
| `booking_error` 10 | `places_remaining(party_sizes)` | killed | (crashes) |
| `booking_error` 11 | `places_remaining(capacity, )` | killed | (crashes) |
| `booking_error` 12 | message wrapped in `XX` | survived | `test_booking_one_over_remaining_is_rejected_with_exact_message` |
| `booking_error` 13 | message lower-cased | survived | `test_booking_one_over_remaining_is_rejected_with_exact_message` |
| `booking_error` 14 | message upper-cased | survived | `test_booking_one_over_remaining_is_rejected_with_exact_message` |
| `places_remaining` 1 | `capacity - sum` to `capacity + sum` | killed | `test_places_remaining` |
| `places_remaining` 2 | `sum(None)` | killed | `test_places_remaining` |

The thin tests only killed mutants that **crash** or that change a calculation they check directly. They missed every boundary change and every message change, because they only asserted `is None` or `is not None`.

### 6.5 Killing the survivors

Worked example first: `test_party_size_of_one_is_allowed` killed mutants 1 and 2 (8 left). Then:

| Test added | Technique |
|---|---|
| `test_party_size_of_zero_is_rejected_with_exact_message` | Lower boundary (0), exact message |
| `test_party_size_at_maximum_is_allowed` | Upper boundary (4) |
| `test_party_size_one_above_maximum_is_rejected_with_exact_message` | Upper boundary + 1 (5), exact message |
| `test_custom_max_party_is_respected` | Non-default `max_party` (6 allowed, 7 rejected) |
| `test_booking_that_exactly_fills_the_event_is_allowed` | Exactly full |
| `test_booking_one_over_remaining_is_rejected_with_exact_message` | One over, exact message |

**Final result: 16 of 16 killed.**

### 6.6 Commits and merge

```bash
echo "mutants/" >> .gitignore     # generated output, never committed
git add app/booking_rules.py app/bookings.py
git commit -m "Extract booking rules into plain functions"                 # 811eeb3
git add .gitignore pyproject.toml uv.lock tests/test_booking_rules.py
git commit -m "Add mutation testing and tests that kill every mutant"      # 22de02b
git push -u origin test/effectiveness
gh pr create --base main          # PR #12, with before/after scores
gh pr merge --merge --delete-branch
```

The refactor and the tests are separate commits, so a reviewer can check the refactor did not change behaviour before reading the new tests.

### 6.7 Stretch: seeded fault

`MAX_PARTY = 4` was changed to `5` and the suite was run:

```text
FAILED tests/test_booking_rules.py::test_party_size_one_above_maximum_is_rejected_with_exact_message
1 failed, 25 passed
```

The change was undone with `git checkout -- app/booking_rules.py` (26 passed) and not committed. A seeded fault is a quick, manual form of mutation testing: if you break the code on purpose and nothing fails, the tests are too weak.

---

## 7. Results: coverage and mutation score

### Coverage after

```text
app/booking_rules.py      11      0   100%
app/bookings.py           46      1    98%   24
TOTAL                    201     21    90%
26 passed
```

### Before and after

| Measure | Before | After |
|---|---|---|
| `app/bookings.py` coverage | 96% | 98% |
| `app/booking_rules.py` coverage | 82% (thin tests) | 100% |
| Whole app coverage | 89% | 90% |
| Mutation score | 6 / 16 (37.5%) | 16 / 16 (100%) |
| Test count | 16 | 26 |

The line still missing in `bookings.py` (24) is the `"Please enter a number of places."` branch for non-numeric input. That is the open regression test for #7 (see section 11).

---

## 8. Traceability

| Req | Defect | Test(s) | Fix commit | PR | Status |
|---|---|---|---|---|---|
| R1 | #7 | `booking_rules` boundary tests (0, 1, 4, 5) | `811eeb3` (refactor) | #12 | Behaviour fixed, issue open |
| R2 | #1 | `test_bookings_cannot_exceed_capacity`, `test_booking_that_exactly_fills_the_event_is_allowed`, `test_booking_one_over_remaining_is_rejected_with_exact_message` | `6634697` | #9 | Closed |
| R3 | #2 | `test_user_can_hold_only_one_booking_per_event` | `7fd0603` | #10 | Closed |
| R4 | #3 | `test_events_that_have_started_cannot_be_booked` | `2b7f934` | #11 | Closed |
| R5 | #4, #5 | none yet | none | none | Open (Lab 4) |
| R6 | #6 | none yet | none | none | Open (Lab 4) |
| R7 | #8 | none yet | none | none | Open |

---

## 9. Git history

`main` after Labs 0 to 3 (newest first):

```text
516cfdb  Merge pull request #12 from wilbursummerson/test/effectiveness
22de02b  Add mutation testing and tests that kill every mutant
811eeb3  Extract booking rules into plain functions
8e73e4e  Merge pull request #11 from wilbursummerson/fix/no-booking-started-events
2b7f934  Reject bookings for events that have started (fixes #3)
c1f12fe  Add failing test for booking events that have started (#3)
adc787e  Merge pull request #10 from wilbursummerson/fix/one-booking-per-user
7fd0603  Allow only one booking per user per event (fixes #2)
4c5261b  Add failing test for duplicate bookings (#2)
40b595e  Merge pull request #9 from wilbursummerson/fix/overbooking
6634697  Reject bookings that exceed capacity (fixes #1)
a7fc39b  Add failing test for overbooking (#1)
cafbe3b  Add defect report and pull request templates
```

Each fix shows a failing test commit followed by a fix commit, merged through a pull request.

Note: the commit messages were reworded once after merging (an attribution trailer was removed) and `main` was force-pushed. The code did not change. The pages for PRs #9 to #11 still list the original commit IDs.

---

## 10. Test inventory

### `tests/test_bookings.py` (route tests)

| Test | Origin | Checks |
|---|---|---|
| `test_book_event` | AI draft | Status 302 only (weak) |
| `test_booking_saved` | AI draft | One booking saved |
| `test_my_bookings_page_loads` | AI draft | Status 200 only (weak) |
| `test_cancel_booking` | AI draft | Status 302 only (weak) |
| `test_bookings_cannot_exceed_capacity` x2 | Lab 2, #1 | Exactly full allowed, one over rejected |
| `test_user_can_hold_only_one_booking_per_event` | Lab 2, #2 | Second booking rejected |
| `test_events_that_have_started_cannot_be_booked` x2 | Lab 2, #3 | +1 minute allowed, -1 minute rejected |

### `tests/test_booking_rules.py` (unit tests)

| Test | Origin | Boundary |
|---|---|---|
| `test_places_remaining` | Lab 3 thin | Arithmetic |
| `test_valid_booking_has_no_error` | Lab 3 thin | Typical value |
| `test_full_event_is_rejected` | Lab 3 thin | Full event |
| `test_party_size_of_one_is_allowed` | Lab 3 worked example | 1 |
| `test_party_size_of_zero_is_rejected_with_exact_message` | Lab 3 | 0 |
| `test_party_size_at_maximum_is_allowed` | Lab 3 | 4 |
| `test_party_size_one_above_maximum_is_rejected_with_exact_message` | Lab 3 | 5 |
| `test_custom_max_party_is_respected` | Lab 3 | 6 / 7 with `max_party=6` |
| `test_booking_that_exactly_fills_the_event_is_allowed` | Lab 3 | Exactly full |
| `test_booking_one_over_remaining_is_rejected_with_exact_message` | Lab 3 | One over |

Plus the existing tests in `tests/test_auth.py` and `tests/test_events.py`. **Total: 26, all passing.**

---

## 11. Open items and risks

| Item | Detail | Suggested action |
|---|---|---|
| #4, #5, #6 security defects | Logged with severity High. Lab 4 covers these with Bandit, pip-audit and failing tests. | Use these issue numbers in Lab 4 rather than creating new ones. |
| #7 behaviour fixed without a test | The Lab 3 refactor rejects zero, negative and non-numeric party sizes, but no route-level test proves `"abc"` gives a message instead of a 500 (line 24 uncovered). | Write a failing-first route test for `"abc"`, then close #7 with a PR. |
| #8 places left | Template still uses `bookings\|length`. | Test that the event page shows `capacity - sum(party_size)`, then use `places_remaining()` in the view. |
| Weak AI-generated route tests | Three original tests only check status codes. | Lab 2 Stretch: rewrite one so it fails when the feature breaks. |
| Started-event boundary | An event starting exactly "now" is shown on the index (`>=`) but rejected for booking (`<=`). The two disagree only at the exact instant. | Acceptable; note it if asked about consistency. |

---

## 12. How to apply this to Assignment 1

**Setup**
- [ ] Clone, `uv sync`, `init-db`, `seed`, `uv run pytest`, run the app and use the feature.
- [ ] Find the draft commit with `git log --author=...` and list its files with `git show --stat`.
- [ ] Check Issues are enabled and `gh repo set-default` points to your repository.

**Inspection**
- [ ] Tabulate the feature's requirements from Appendix A of the brief.
- [ ] Add both templates to `main` and push before logging anything.
- [ ] Run the checklist over every touched function and template.
- [ ] Reproduce every suspicion before logging it.
- [ ] One issue per defect, fully filled in, with a priority label you can justify (impact x likelihood).

**Testing, for each defect**
- [ ] `fix/<name>` branch from an up-to-date `main`.
- [ ] Failing boundary test, committed alone: `Add failing test for <x> (#n)`.
- [ ] Smallest fix, full suite green, commit: `<what it does> (fixes #n)`.
- [ ] PR with the template filled in honestly (including AI use), merge commit, issue closed.

**Test effectiveness**
- [ ] Record coverage before changing anything.
- [ ] Extract the rules into plain functions; confirm the suite still passes.
- [ ] Configure mutmut, record the score before, kill survivors one by one (`rm -rf mutants` each time), record the score after.
- [ ] Two commits (refactor, then tests), PR with the before/after numbers.

**Be ready to explain**
- Why the test comes before the fix.
- Why each fix has its own branch and pull request.
- Why high coverage did not mean good tests, and what mutation testing showed instead.
- How you prioritised the defects.

---

## Appendix A: defect confirmation script

Run from the repository root with `uv run python confirm_defects.py`, against the original draft code. It uses a fresh in-memory database and does not touch the app's real data.

```python
"""Confirm suspected Lab 1 defects against a fresh in-memory app."""
import sys
from datetime import timedelta
sys.path.insert(0, ".")
from app import create_app
from app.extensions import db
from app.models import Booking, Event, User, utcnow

app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
                  "WTF_CSRF_ENABLED": False, "PROPAGATE_EXCEPTIONS": False})

def user(name):
    u = User(username=name); u.set_password("password123"); db.session.add(u); db.session.commit(); return u

def login(c, name):
    c.post("/auth/logout")
    c.post("/auth/login", data={"username": name, "password": "password123"})

def total(e):
    return sum(b.party_size for b in Booking.query.filter_by(event_id=e.id))

with app.app_context():
    db.create_all()
    alice, bob, carol = user("alice"), user("bob"), user("carol")
    soon = utcnow() + timedelta(days=7)
    small = Event(title="Small", description="d", location="l", starts_at=soon, capacity=4, organiser=alice)
    big = Event(title="Big", description="d", location="l", starts_at=soon, capacity=50, organiser=alice)
    past = Event(title="Past", description="d", location="l", starts_at=utcnow() - timedelta(days=1), capacity=50, organiser=alice)
    db.session.add_all([small, big, past]); db.session.commit()
    c = app.test_client()

    login(c, "bob")
    c.post(f"/events/{small.id}/book", data={"party_size": "4"})
    c.post(f"/events/{small.id}/book", data={"party_size": "1"})
    print("R2 overbooking: capacity 4, booked", total(small))

    c.post(f"/events/{big.id}/book", data={"party_size": "1"})
    c.post(f"/events/{big.id}/book", data={"party_size": "1"})
    print("R3 duplicate: bob's bookings on Big =", Booking.query.filter_by(event_id=big.id, user_id=bob.id).count())

    c.post(f"/events/{past.id}/book", data={"party_size": "1"})
    print("R4 past event: bookings on Past =", Booking.query.filter_by(event_id=past.id).count())

    r = c.post(f"/events/{big.id}/book", data={"party_size": "abc"})
    print("R1 non-numeric party_size: status", r.status_code)
    c.post(f"/events/{big.id}/book", data={"party_size": "-3"})
    print("R1 negative party_size accepted:", Booking.query.filter_by(party_size=-3).count() == 1)

    page = c.get(f"/events/{big.id}").get_data(as_text=True)
    line = [l.strip() for l in page.splitlines() if "Places left" in l][0]
    print("R7 places left shown:", line, "| true remaining:", big.capacity - total(big))

    bob_booking = Booking.query.filter_by(user_id=bob.id).first().id
    login(c, "carol")
    c.post(f"/bookings/{bob_booking}/cancel")
    print("R5 carol cancelled bob's booking:", db.session.get(Booking, bob_booking) is None)

    r = c.get("/bookings", query_string={"q": "' OR 1=1 --"}).get_data(as_text=True)
    print("R5 SQL injection: carol's filter shows bob's events:", "Big" in r or "Small" in r)

    c.post(f"/events/{big.id}/book", data={"party_size": "1", "note": "<script>alert(1)</script>"})
    login(c, "alice")
    print("R6 XSS: raw script tag in organiser page:",
          "<script>alert(1)</script>" in c.get(f"/events/{big.id}").get_data(as_text=True))
```

---

## Appendix B: glossary

| Term | Meaning |
|---|---|
| Boundary test | A test just inside and just outside a limit, where defects tend to cluster. |
| Coverage | The share of code lines that ran during the tests. It says nothing about whether the tests check the right results. |
| Defect | A difference between what the code does and what the requirements say, confirmed by reproducing it. |
| Fixture | Reusable test setup in `conftest.py` (for example `client`, `alice`, `event`). |
| IDOR | Insecure direct object reference: acting on a record just by knowing its id, without an ownership check. |
| ISO/IEC 25010 | The product quality model: functional suitability, reliability, security, maintainability and so on. |
| Mutant | A copy of the code with one small deliberate change. **Killed** if a test fails, **survived** if every test still passes. |
| Mutation score | Killed mutants divided by total mutants. A better measure of test strength than coverage. |
| `parametrize` | pytest feature that runs one test with several sets of inputs. |
| Regression test | A test kept after a fix so the defect cannot return unnoticed. |
| Seeded fault | A bug planted on purpose to check that the tests catch it. |
