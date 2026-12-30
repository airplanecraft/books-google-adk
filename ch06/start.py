"""Read, validate and compare two local packet documents.
Book: Chapter 6, section 6.1
Run: python lab.py run try06 --code P7
"""
import json
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError


# region: candidate
def candidate(case, source, revision, raw, key="device"):
    fields = json.loads(raw)
    row = dict(case=case, source=source, revision=revision, raw=raw)
    if key in fields:
        row["value"] = fields[key]
    return row
# endregion


# region: evidence
class Evidence(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    case: str = Field(pattern=r"^P[0-9]+$")
    source: Literal["form", "invoice"]
    revision: int = Field(ge=1)
    raw: str
    value: Annotated[str, Field(pattern=r"\S")]
# endregion


# region: compare
def compare(case, revision, records):
    if len(records) != 2:
        return "incomplete"
    if {r.source for r in records} != {"form", "invoice"}:
        return "incomplete"
    if any((r.case, r.revision) != (case, revision) for r in records):
        return "incomplete"
    if records[0].value != records[1].value:
        return "conflict"
    return "awaiting review"
# endregion


# region: packet
def review(case, revision, documents, key="device"):
    records = []
    rows = []
    for source, raw in documents:
        data = candidate(case, source, revision, raw, key)
        try:
            record = Evidence.model_validate(data)
        except ValidationError as error:
            issue = error.errors()[0]
            rows.append(f"{case} r{revision} {source} rejected "
                        f"{issue['loc'][0]} {issue['type']} raw={raw}")
            continue
        records.append(record)
        rows.append(f"{case} r{revision} {source} valid "
                    f"value={record.value} raw={record.raw}")
    rows.append(f"{case} r{revision} {compare(case, revision, records)}")
    return rows
# endregion


def execute(code: str) -> list[str]:
    form = '{"device":"A"}'
    invoice = '{"device":"B"}'
    if code == "P8":
        invoice = '{}'
    elif code == "P9":
        invoice = '{"device":3}'
    elif code == "P10":
        invoice = '{"device":""}'
    first = [("form", form), ("invoice", invoice)]
    second = [("form", form), ("invoice", form)]
    return review(code, 1, first) + review(code, 2, second)
