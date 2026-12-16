from check_staff import (
    check_accuracy,
    check_completeness,
    check_consistency,
    check_timeliness,
    check_uniqueness,
    check_validity,
    k_anonymity,
)


UNITS = {"U01": "Компьютерийн ухааны тэнхим"}


def row(**overrides):
    base = {
        "staff_id": "S10001",
        "lastname": "Бат",
        "firstname": "Болд",
        "unit_id": "U01",
        "unit_name": UNITS["U01"],
        "job_title": "Багш",
        "education": "Магистр",
        "email": "bold.b@example.test",
        "ext_phone": "1234",
        "room": "304",
        "hire_date": "2015-09-01",
        "updated_at": "2026-03-01",
    }
    base.update(overrides)
    return base


def rows_of(*records):
    return list(enumerate(records, start=2))


def codes(findings):
    return [(number, reason.split()[0]) for number, reason in findings]


def test_u1_exact_duplicate_flags_only_lower_row():
    assert codes(check_uniqueness(rows_of(row(), row()))) == [(3, "U1")]


def test_u2_reused_id_for_different_person_flags_lower_row():
    other = row(firstname="Сүх", email="other@example.test")
    assert codes(check_uniqueness(rows_of(row(), other))) == [(3, "U2")]


def test_uniqueness_distinct_rows_without_id_conflict():
    assert check_uniqueness(rows_of(row(), row(staff_id="S10002"))) == []


def test_completeness_flags_blank_and_confusable_placeholder():
    sample = row(email=" ", room="мэдээлэл байхгvй")
    assert codes(check_completeness(rows_of(sample))) == [(2, "C1"), (2, "C2")]


def test_completeness_allows_blank_optional_fields():
    assert check_completeness(rows_of(row(ext_phone="", room=" "))) == []


def test_validity_rejects_malformed_fields_and_future_hire_date():
    sample = row(
        staff_id="S12", email="a@b.co;c@d.co", ext_phone="123", room="321a",
        hire_date="2026-09-02", updated_at="2026-02-30",
    )
    assert codes(check_validity(rows_of(sample))) == [
        (2, "V1"), (2, "V2"), (2, "V3"), (2, "V4"), (2, "V6"), (2, "V7"),
    ]


def test_validity_rejects_non_iso_hire_date():
    assert codes(check_validity(rows_of(row(hire_date="2020/01/02")))) == [(2, "V5")]


def test_validity_accepts_cyrillic_room_suffix_and_as_of_hire_date():
    sample = row(ext_phone="0001", room="321а", hire_date="2026-09-01")
    assert check_validity(rows_of(sample)) == []


def test_missing_values_are_not_recounted_as_format_violations():
    sample = row(email="", ext_phone="0", room="мэдээлэл байхгvй", updated_at="-")
    assert codes(check_completeness(rows_of(sample))) == [
        (2, "C1"), (2, "C1"), (2, "C2"), (2, "C2"),
    ]
    assert check_validity(rows_of(sample)) == []


def test_consistency_rejects_whitespace_latin_confusable_and_unknown_categories():
    sample = row(lastname="Бат ", firstname="Бoлд", job_title="Оюутан", education="магистр")
    assert codes(check_consistency(rows_of(sample))) == [
        (2, "S1"), (2, "S2"), (2, "S3"), (2, "S4"),
    ]


def test_consistency_accepts_hyphenated_cyrillic_name_and_listed_categories():
    sample = row(firstname="Ган-Эрдэнэ", job_title="Ахлах багш", education="Доктор")
    assert check_consistency(rows_of(sample)) == []


def test_accuracy_flags_unknown_id_and_wrong_name_separately():
    samples = rows_of(row(unit_id="U99"), row(unit_name=UNITS["U01"] + " "))
    assert codes(check_accuracy(samples, UNITS)) == [(2, "A1"), (3, "A2")]


def test_accuracy_accepts_exact_reference_and_skips_missing_unit_name():
    assert check_accuracy(rows_of(row(), row(unit_name="")), UNITS) == []


def test_timeliness_flags_day_before_two_year_boundary():
    assert codes(check_timeliness(rows_of(row(updated_at="2024-08-31")))) == [(2, "T1")]


def test_timeliness_accepts_exact_two_year_boundary():
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"))) == []


def test_unparseable_date_only_triggers_validity_rule():
    samples = rows_of(row(updated_at="2024-02-30"))
    assert codes(check_validity(samples)) == [(2, "V7")]
    assert check_timeliness(samples) == []


def test_k_anonymity_counts_singleton_combinations():
    samples = rows_of(row(), row(staff_id="S10002"), row(staff_id="S10003", education="Доктор"))
    assert k_anonymity(samples) == [4]


def test_k_anonymity_no_singletons_in_repeated_group():
    assert k_anonymity(rows_of(row(), row(staff_id="S10002"))) == []
