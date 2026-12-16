#!/usr/bin/env python3
"""Зохиомол хэрэглэгчийн CSV-г шаардлагаар нь шалгана."""

import argparse
import csv
import re
from collections import defaultdict

FIELDS = ("name", "email", "age", "country", "role")
EMAIL = re.compile(r"[^@\s,;]+@[^@.\s,;]+(?:\.[^@.\s,;]+)+")


def check(path):
    problems = []
    addresses = defaultdict(list)
    with open(path, encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != list(FIELDS):
            return 0, ["Толгой мөр name,email,age,country,role дараалалтай байх ёстой"]

        count = 0
        for n, row in enumerate(reader, start=2):
            count += 1
            empty = [field for field in FIELDS if not (row[field] or "").strip()]
            if empty:
                problems.append(f"Мөр {n}: хоосон талбар — {', '.join(empty)}")

            email = row["email"]
            if "email" not in empty:
                addresses[email.strip().casefold()].append(n)
                if not EMAIL.fullmatch(email):
                    problems.append(f"Мөр {n}: и-мэйлийн формат буруу — {email}")

            if "age" not in empty:
                age_text = row["age"]
                try:
                    age = int(age_text)
                except ValueError:
                    problems.append(f"Мөр {n}: age={age_text} — бүхэл тоо биш")
                else:
                    if not 0 < age < 120:
                        problems.append(f"Мөр {n}: age={age} — мужаас гадуур")

    if count != 20:
        problems.insert(0, f"Мөрийн тоо: {count}, хүлээгдсэн 20")
    for address, lines in addresses.items():
        if len(lines) > 1:
            line_list = ", ".join(map(str, lines))
            problems.append(f"Мөр {line_list}: {address} — давхардсан")
    return count, problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    args = parser.parse_args()
    count, problems = check(args.file)
    print(f"Шалгасан өгөгдлийн мөр: {count}")
    for problem in problems:
        print(problem)
    print(f"Нийт асуудал: {len(problems)}")
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())
