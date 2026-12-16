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
