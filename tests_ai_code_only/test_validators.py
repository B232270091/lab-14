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
