# Ажил 2 — Нэгжийн тестийн хоёр оролт

- **Туслах** OpenAI Codex, GPT-6, тусдаа хоёр сешн
- **Огноо** 2026-12-16 (Улаанбаатар)

## Зөвхөн хэрэгжүүлэлт

````text
Write a self-contained pytest module that characterizes the current behavior of the functions below using import validators. You have implementation code only and no requirements. Include ordinary examples and boundary inputs for every implemented decision. Do not add input contracts not implemented. Return one fenced Python code block only. Do not run tools.

validators.py (implementation only)
def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
````

### Түүхий хариу

```python
import pytest

import validators


@pytest.mark.parametrize(
    ("email", "expected"),
    [
        ("alice@example.com", True),
        ("alice.example.com", False),
        ("test.com", False),
        ("", False),
        ("@", True),
        ("alice@@example.com", True),
        ("alice@test.com", False),
        ("@test.com", False),
        ("alice@example.com@test.com", False),
        ("alice@sub.test.com", True),
        ("alice@TEST.COM", True),
        ("alice@test.com ", True),
    ],
)
def test_is_valid_email(email, expected):
    assert validators.is_valid_email(email) is expected


@pytest.mark.parametrize(
    ("password", "expected"),
    [
        ("", "weak"),
        ("abc1234", "weak"),
        ("abc12345", "strong"),
        ("abc123456", "strong"),
        ("abcdefgh", "medium"),
        ("12345678", "medium"),
        ("!!!!!!!!", "medium"),
        ("abcdefg²", "strong"),
        ("1234567é", "strong"),
    ],
)
def test_password_strength(password, expected):
    assert validators.password_strength(password) == expected
```

## Спецификаци ба хэрэгжүүлэлт

````text
Write a self-contained, parametrized pytest module for validators.py below. Use its full docstring as the oracle: if the code and the specification conflict, assert the SPECIFICATION and let that test fail. Make every stated email rule individually testable with inputs that satisfy the other rules, and cover the password length and category edges. Do not invent rules. For ambiguous examples, choose an interpretation and briefly explain it in a code comment. Use import validators and pytest only. No xfail and no source edits. Do not run any tools. Return exactly one fenced Python code block.

Complete validators.py
"""
Лаб 14, Ажил 2-ын бай модуль.

СПЕЦИФИКАЦИ (бизнесийн шаардлага):
  is_valid_email(email):
    1. '@' тэмдэгт яг НЭГ байх ёстой.
    2. '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.' байх ёстой (домэйн: b.co г.м).
    3. '@'-ийн өмнөх хэсэг хоосон биш байх ёстой.
    4. test.com домэйныг (дотоод тестийн домэйн тул) хүлээж авахгүй.
    Бүгд биелвэл True, эс бөгөөс False.

  password_strength(pw):
    'weak'   — урт < 8
    'medium' — урт >= 8, гэхдээ тоо ЭСВЭЛ үсэг дутуу
    'strong' — урт >= 8, дор хаяж нэг тоо БА нэг үсэгтэй

АНХААР: Хэрэгжүүлэлт спецификациас зөрсөн байж болно —
AI-гаар тест бичүүлээд аль нь буруугаа олох нь таны ажил.
"""


def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
````

### Түүхий хариу

```python
import pytest
import validators


@pytest.mark.parametrize(
    ("email", "expected"),
    [
        pytest.param("a@b.co", True, id="one-at-and-one-domain-dot"),
        pytest.param("a.b@sub.example.co", True, id="multiple-domain-dots"),
        # With no @, the rules about either side of it cannot be tested independently.
        pytest.param("a.b.co", False, id="missing-at"),
        pytest.param("a@b@c.co", False, id="multiple-at-signs"),
        pytest.param("a.b@co", False, id="dot-only-before-at"),
        pytest.param("@b.co", False, id="empty-local-part"),
        pytest.param("a@test.com", False, id="blocked-domain"),
        # Interpret the block as an exact, case-sensitive match of the domain text.
        pytest.param("a@sub.test.com", True, id="subdomain-of-blocked-domain"),
        pytest.param("a@test.com.example", True, id="blocked-domain-as-prefix"),
        pytest.param("a@TEST.COM", True, id="uppercase-domain"),
        # The dot requirement is literal and does not require domain labels.
        pytest.param("a@.", True, id="domain-with-only-a-dot"),
    ],
)
def test_is_valid_email(email, expected):
    assert validators.is_valid_email(email) is expected


@pytest.mark.parametrize(
    ("password", "expected"),
    [
        pytest.param("", "weak", id="empty"),
        pytest.param("abcdef1", "weak", id="seven-with-letter-and-digit"),
        pytest.param("abcdefg1", "strong", id="eight-with-letter-and-digit"),
        pytest.param("abcdefg12", "strong", id="nine-with-letter-and-digit"),
        pytest.param("abcdefgh", "medium", id="eight-without-digit"),
        pytest.param("12345678", "medium", id="eight-without-letter"),
        pytest.param("!!!!!!!!", "medium", id="eight-without-either-category"),
        pytest.param("abcdefghi", "medium", id="nine-without-digit"),
        pytest.param("123456789", "medium", id="nine-without-letter"),
        pytest.param("a1!!!!!!", "strong", id="exactly-one-letter-and-one-digit"),
        pytest.param("a1      ", "strong", id="spaces-count-toward-length"),
        # Interpret letter and digit as Unicode categories, including а and ١.
        pytest.param("а١!!!!!!", "strong", id="non-ascii-letter-and-digit"),
    ],
)
def test_password_strength(password, expected):
    assert validators.password_strength(password) == expected
```
