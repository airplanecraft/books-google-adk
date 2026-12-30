"""Diagnose prerequisites with independent examples.
Book: Chapter 6, section 6.1
Run: python lab.py check try06 --entry
"""


def diagnose(chapter: str) -> None:
    """Ask for a prediction before showing feedback, without loading the workspace."""
    if chapter == "06":
        guide = "Enter Z for zero units, M for no row, S for stopped before the tool body."
        questions = [
            ("A: quantity 0. B: missing. C: call proposed, body count 0.", "ZMS"),
            ("A: missing. B: body never entered. C: row found with quantity 0.", "MSZ"),
        ]
        review = "Review Sections 2.3 and 5.3. Check the returned fields and body counter."
    elif chapter == "08":
        guide = "Enter Y for yes or N for no, one letter per question."
        questions = [
            ("A: Can revision 4 alone distinguish A@4 from B@4?\n"
             "B: Can source A alone distinguish A@4 from A@5?", "NN"),
            ("A: For two valid slips A@4 and B@4, does the source distinguish them?\n"
             "B: Does a shared revision guarantee equal quantities?", "YN"),
        ]
        review = "Review Sections 7.1 and 7.3. Keep the original labels and the revision."
    elif chapter == "10":
        guide = "D for delegation as a tool, T for transfer, U for insufficient evidence."
        questions = [
            ("A: desk returns a tool result to intake. Intake answers.\n"
             "B: intake calls transfer_to_agent. Desk answers.\n"
             "C: only the final words are saved.", "DTU"),
            ("A: two replies both say conflict. No events survive.\n"
             "B: transfer_to_agent hands control to claims. Claims answers.\n"
             "C: claims returns a tool result. Intake answers.", "UTD"),
        ]
        review = "Review Chapters 4, 5 and 7, then Sections 9.2 and 9.3. Trace who answered."
    elif chapter == "14":
        guide = ("Should this pending review go ahead? Use Y or N. "
                 "All unmentioned details match. The original must be available.")
        questions = [
            ("A: request r7, original verified, current r7.\n"
             "B: request r7, original verified, current r8.\n"
             "C: request r7, original absent, current r7.", "YNN"),
            ("A: reply belongs to another session.\n"
             "B: request r9, verified original, current r9.\n"
             "C: right filename but changed contents.", "NYN"),
        ]
        review = "Review Chapters 8 and 12 and Sections 13.1 and 13.4. Match the request and its evidence."
    elif chapter == "15":
        guide = "Reuse this result? Y or N. A and B may finish in either order."
        questions = [
            ("A: B finished first. Its packet, source and revision still match.\n"
             "B: A completed on a previous packet revision.\n"
             "C: the caller lost the response and has no saved outcome.", "YNN"),
            ("A: the right revision came from a different source.\n"
             "B: B timed out with no saved outcome.\n"
             "C: A finished last and all requested identifiers match.", "NNY"),
        ]
        review = "Review Sections 12.3 and 14.4. Check completion and identity separately."
    elif chapter == "18":
        guide = "A for an incorrect acceptance, R for an incorrect refusal."
        questions = [
            ("A: a stale approval created a filing.\n"
             "B: a fully verified request was refused despite meeting every rule.", "AR"),
            ("A: the desk rejected a complete, authorized request in error.\n"
             "B: the desk filed a packet without the required evidence.", "RA"),
        ]
        review = "Review Sections 5.3, 16.1 and 17.3. Compare the intended outcome with the actual row."
    elif chapter in ("19", "20"):
        guide = "Can the desk make a new filing? Y or N. All other required checks pass."
        questions = [
            ("A: the approved revision is out of date.\n"
             "B: an identical request already has a committed receipt.\n"
             "C: approval is current, originals verified, no previous filing.", "NNY"),
            ("A: new request, current approval, verified originals.\n"
             "B: a perfect tool score with no required approval.\n"
             "C: the original cannot be found.", "YNN"),
        ]
        review = ("Review Sections 6.2, 10.4 and 18.4 before combining the checks."
                  if chapter == "19" else "Review Section 19.4 and verify the business row.")
    else:
        raise SystemExit("Entry checks cover Chapters 6, 8, 10, 14, 15, 18, 19 and 20.")
    print(guide)
    for index, (question, key) in enumerate(questions):
        print(question)
        try:
            choice = input("Letters in order: ")
        except EOFError:
            raise SystemExit("Stopped. Run the entry check in a terminal.") from None
        if "".join(choice.upper().split()) == key:
            print("Ready. Continue with the demo.")
            return
        print(review)
        if index == 0:
            print("Try another example.")
    raise SystemExit("Retry the entry check after reading the suggested sections.")
