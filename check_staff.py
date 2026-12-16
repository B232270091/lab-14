#!/usr/bin/env python3
"""Өгөгдлийн толинд заасан зургаан хэмжүүрээр staff.csv-г шалгана."""

import argparse
import csv
import re
import unicodedata
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)
STALE_BEFORE = date(2024, 9, 1)
REQUIRED_FIELDS = (
    "staff_id", "lastname", "firstname", "unit_id", "unit_name", "job_title",
    "education", "email", "hire_date", "updated_at",
)
OPTIONAL_FIELDS = ("ext_phone", "room")
JOB_TITLES = {
    "Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
    "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
    "Инженер", "Менежер",
}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
ID_PATTERN = re.compile(r"S[0-9]{5}")
EMAIL_PATTERN = re.compile(r"[^@\s,;]+@[^@.\s,;]+(?:\.[^@.\s,;]+)+")
ROOM_PATTERN = re.compile(r"[0-9]{3}(.)?")
DATE_PATTERN = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
PLACEHOLDER_TRANSLATION = str.maketrans({"e": "е", "a": "а", "o": "о", "v": "ү"})


def load(path):
    """CSV мөрийг толгойг 1 гэж тоолсон дугаартай ачаална."""
    with open(path, encoding="utf-8-sig", newline="") as source:
        return list(enumerate(csv.DictReader(source), start=2))


def is_placeholder(value):
    text = " ".join(value.casefold().split())
    return text in {"-", "0"} or text.translate(PLACEHOLDER_TRANSLATION) == "мэдээлэл байхгүй"


def has_value(value):
    return bool(value.strip()) and not is_placeholder(value)


def is_cyrillic_letter(char):
    return char.isalpha() and unicodedata.name(char, "").startswith("CYRILLIC ")


def parse_date(value):
    if not DATE_PATTERN.fullmatch(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def check_uniqueness(rows):
    found = []
    seen_rows = set()
    first_person_by_id = {}
    for n, row in rows:
        key = tuple(sorted(row.items()))
        if key in seen_rows:
            found.append((n, "U1 яг ижил мөр"))
        seen_rows.add(key)

        staff_id = row["staff_id"]
        name = (row["lastname"], row["firstname"])
        if ID_PATTERN.fullmatch(staff_id) and all(has_value(part) for part in name):
            first_name = first_person_by_id.setdefault(staff_id, name)
            if name != first_name:
                found.append((n, "U2 нэг staff_id өөр овог/нэртэй"))
    return found


def check_completeness(rows):
    found = []
    for n, row in rows:
        for field in REQUIRED_FIELDS:
            if not has_value(row[field]):
                found.append((n, f"C1 {field} дутуу"))
        for field in OPTIONAL_FIELDS:
            if is_placeholder(row[field]):
                found.append((n, f"C2 {field} орлуулагч утгатай"))
    return found


def check_validity(rows):
    found = []
    for n, row in rows:
        if has_value(row["staff_id"]) and not ID_PATTERN.fullmatch(row["staff_id"]):
            found.append((n, "V1 staff_id S + 5 орон байх ёстой"))
        if has_value(row["email"]) and not EMAIL_PATTERN.fullmatch(row["email"]):
            found.append((n, "V2 email нэг хаягтай, локал@домэйн.tld хэлбэртэй байна"))
        if has_value(row["ext_phone"]) and not re.fullmatch(r"[0-9]{4}", row["ext_phone"]):
            found.append((n, "V3 ext_phone 4 орон байх ёстой"))
        room = row["room"]
        if has_value(room):
            parts = ROOM_PATTERN.fullmatch(room)
            suffix = parts[1] if parts else None
            if not parts or (suffix and not (suffix.islower() and is_cyrillic_letter(suffix))):
                found.append((n, "V4 room 3 орон, сонголтоор нэг кирилл жижиг үсэгтэй байна"))

        if has_value(row["hire_date"]):
            hired = parse_date(row["hire_date"])
            if hired is None:
                found.append((n, "V5 hire_date хүчинтэй YYYY-MM-DD огноо биш"))
            elif hired > AS_OF:
                found.append((n, "V6 hire_date as-of огнооноос хойш"))
        if has_value(row["updated_at"]) and parse_date(row["updated_at"]) is None:
            found.append((n, "V7 updated_at хүчинтэй YYYY-MM-DD огноо биш"))
    return found


def check_consistency(rows):
    found = []
    for n, row in rows:
        for field in ("lastname", "firstname"):
            value = row[field]
            if not has_value(value):
                continue
            if any(char.isspace() for char in value):
                found.append((n, f"S1 {field} илүү зайтай"))
            if any(not (char.isspace() or char == "-" or is_cyrillic_letter(char)) for char in value):
                found.append((n, f"S2 {field} кирилл бичлэг зөрчсөн"))
        if has_value(row["job_title"]) and row["job_title"] not in JOB_TITLES:
            found.append((n, "S3 job_title зөвшөөрсөн жагсаалтад алга"))
        if has_value(row["education"]) and row["education"] not in EDUCATION:
            found.append((n, "S4 education стандарт бичлэгтэй таарахгүй"))
    return found


def check_accuracy(rows, units):
    found = []
    for n, row in rows:
        unit_id, unit_name = row["unit_id"], row["unit_name"]
        if not has_value(unit_id):
            continue
        if unit_id not in units:
            found.append((n, "A1 unit_id лавлахад алга"))
        elif has_value(unit_name) and unit_name != units[unit_id]:
            found.append((n, "A2 unit_name лавлахтай яг таарахгүй"))
    return found


def check_timeliness(rows):
    found = []
    for n, row in rows:
        updated = parse_date(row["updated_at"])
        if updated is not None and updated < STALE_BEFORE:
            found.append((n, "T1 updated_at 2024-09-01-ээс өмнөх"))
    return found


def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас танигчийн хослолоор ганц мөр таарсан мөрүүдийг буцаана."""
    keys = [(n, tuple(row[field] for field in qi)) for n, row in rows]
    counts = Counter(key for _, key in keys)
    return [n for n, key in keys if counts[key] == 1]


DIMENSIONS = [
    ("Uniqueness", check_uniqueness),
    ("Completeness", check_completeness),
    ("Validity", check_validity),
    ("Consistency", check_consistency),
    ("Accuracy", check_accuracy),
    ("Timeliness", check_timeliness),
]


def profile(staff_path):
    rows = load(staff_path)
    print(f"Өгөгдлийн профиль (нийт {len(rows)} мөр)")
    print("Талбар | Ялгаатай | Хоосон | Орлуулагч")
    for field in (rows[0][1] if rows else ()):
        counts = Counter(row[field] for _, row in rows)
        blanks = sum(count for value, count in counts.items() if not value.strip())
        placeholders = sum(count for value, count in counts.items() if is_placeholder(value))
        print(f"{field} | {len(counts)} | {blanks} | {placeholders}")
        if field in {"education", "job_title", "unit_id"}:
            for value, count in counts.most_common():
                print(f"  {value!r}: {count}")


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {row["unit_id"]: row["unit_name"] for _, row in load(units_path)}
    total, summary = len(rows), {}
    for dim, check in DIMENSIONS:
        found = check(rows, units) if dim == "Accuracy" else check(rows)
        print(f"\n== {dim} ==")
        for n, reason in found:
            print(f"  Мөр {n}: {reason}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, count in summary.items():
        score = f"{100 * (total - count) / total:.1f}%" if total else "—"
        print(f"{dim:<14}{count:>15}{score:>9}")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("staff")
    parser.add_argument("units", nargs="?")
    parser.add_argument("--profile", action="store_true")
    args = parser.parse_args()
    if args.profile:
        profile(args.staff)
    elif args.units:
        run(args.staff, args.units)
    else:
        parser.error("Дүрмийн шалгалтад units.csv файлыг заана.")
