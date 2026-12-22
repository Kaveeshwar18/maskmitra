"""Correct, incorrect and tricky inputs for each data type.

All data is fake. The valid Aadhaar numbers are test numbers published by UIDAI, and the AWS
keys come from the examples in AWS's own documentation.
"""

import time

import pytest

from app.detection.aadhaar import passes_verhoeff
from app.detection.base import Match
from app.detection.detect import detect, drop_overlaps

RANDOM_KEY = "a8F3kP9zQ2mX7vB1nC5tY6wL"


def found(data_type: str, text: str) -> list[str]:
    """The pieces of the text that were recognised as this type."""
    return [text[m.start : m.end] for m in detect(text) if m.data_type == data_type]


@pytest.mark.parametrize(
    "text, expected",
    [
        # correct
        ("My Aadhaar is 9999 4105 7058", ["9999 4105 7058"]),
        ("999999990019", ["999999990019"]),
        ("9999-4105-7058", ["9999-4105-7058"]),
        # incorrect
        ("Parcel 9999 4105 7059", []),  # last digit is wrong
        ("Parcel 123456789010", []),  # checksum is right, but it starts with 1
        ("9999410570581", []),  # 13 digits
        # tricky
        ("my adhar no is 9999 4105 7059", ["9999 4105 7059"]),  # both words and number mistyped
        ("aadhaar 1234 5678 9012", ["1234 5678 9012"]),
        ("Aadhaar" + " blah" * 20 + " 9999 4105 7059", []),  # the word is too far away
        ("Adarsh sent 9999 4105 7059", []),  # a name that looks like the word
        ("in 2024 9999 4105 7058", ["9999 4105 7058"]),  # another number right before it
        ("9999\u00a04105\u20137058", ["9999\u00a04105\u20137058"]),  # copied space and dash
        ("Data: 99 99 41 05 70 58", []),  # a list of small numbers
        ("Aadhaar 99 99 41 05 70 58", ["99 99 41 05 70 58"]),
    ],
)
def test_aadhaar(text: str, expected: list[str]) -> None:
    assert found("AADHAAR", text) == expected


def test_checksum_catches_every_wrong_digit_and_every_swap() -> None:
    number = "999941057058"
    assert passes_verhoeff(number)
    assert passes_verhoeff("2363")  # the worked example on Wikipedia
    for i in range(12):
        for wrong in set("0123456789") - {number[i]}:
            assert not passes_verhoeff(number[:i] + wrong + number[i + 1 :])
    for i in range(11):
        if number[i] != number[i + 1]:
            assert not passes_verhoeff(number[:i] + number[i + 1] + number[i] + number[i + 2 :])


@pytest.mark.parametrize(
    "text, expected",
    [
        # correct
        ("My PAN is ABCDE1234F", ["ABCDE1234F"]),
        ("abcpe1234f", ["abcpe1234f"]),
        # incorrect
        ("ABCDEF1234G", []),  # 6 letters
        ("ABCD1234F", []),  # 4 letters
        ("ABCDE12345F", []),  # 5 digits
        # tricky
        ("PAN_ABCDE1234F", ["ABCDE1234F"]),
        ("GSTIN 27ABCPE1234F1Z5", ["ABCPE1234F"]),  # a GST number contains a PAN
        ("PAN: ABCDE 1234 F", ["ABCDE 1234 F"]),
        ("Here since 2019 I think", []),  # same shape as a PAN with spaces
    ],
)
def test_pan(text: str, expected: list[str]) -> None:
    assert found("PAN", text) == expected


def test_pan_holder_letter_only_raises_confidence() -> None:
    with_holder_letter, without = detect("ABCPE1234F")[0], detect("ABCDE1234F")[0]
    assert with_holder_letter.confidence > without.confidence


@pytest.mark.parametrize(
    "text, expected",
    [
        # correct
        ("9876543210", ["9876543210"]),
        ("+91 98765 43210", ["+91 98765 43210"]),
        ("098765-43210", ["098765-43210"]),
        # incorrect
        ("5876543210", []),  # starts with 5
        ("987654321", []),  # 9 digits
        ("98765432101", []),  # 11 digits
        ("1800 123 4567", []),  # toll-free
        # tricky
        ("wa.me/919876543210", ["919876543210"]),
        ("ph9876543210", ["9876543210"]),
        ("call 9876543210 2 times", ["9876543210"]),
        ("9876543210 9123456789", ["9876543210", "9123456789"]),
        ("ABCD0876543 0987-654-3210", ["0987-654-3210"]),  # once leaked: code used up its digits
        ("My marks are 78 85 92 67 88", []),  # a list of small numbers
        ("Call 98 76 54 32 10", ["98 76 54 32 10"]),
        ("+91 98 76 54 32 10", ["+91 98 76 54 32 10"]),
    ],
)
def test_phone(text: str, expected: list[str]) -> None:
    assert found("PHONE", text) == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        # correct
        ("priya@example.com", ["priya@example.com"]),
        ("Priya.S+work@mail.example.co.in", ["Priya.S+work@mail.example.co.in"]),
        # incorrect
        ("hi @priya", []),
        ("priya@", []),
        ("react@18.2.0", []),
        # tricky
        ("Write to priya@example.com.", ["priya@example.com"]),
        ("9876543210@example.com", ["9876543210@example.com"]),
        ("<priya@my-shop.example.com>", ["priya@my-shop.example.com"]),
    ],
)
def test_email(text: str, expected: list[str]) -> None:
    assert found("EMAIL", text) == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        # correct
        ("priya.fake@okaxis", ["priya.fake@okaxis"]),
        ("9876543210@ybl", ["9876543210@ybl"]),
        # incorrect
        ("priya@example.com", []),  # an email address
        ("react@v18.2.0", []),
        ("hi @priya", []),
        # tricky
        ("Pay priya.fake@okaxis.", ["priya.fake@okaxis"]),
        ("priya.fake@okaxis, priya@example.com", ["priya.fake@okaxis"]),
    ],
)
def test_upi(text: str, expected: list[str]) -> None:
    assert found("UPI", text) == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        # correct
        ("ABCD0123456", ["ABCD0123456"]),
        ("abcd0abc123", ["abcd0abc123"]),
        # incorrect
        ("ABCD1123456", []),  # no zero in 5th place
        ("ABCD01234567", []),  # too long
        # tricky
        ("IFSC:ABCD0123456.", ["ABCD0123456"]),
    ],
)
def test_ifsc(text: str, expected: list[str]) -> None:
    assert found("IFSC", text) == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        # correct
        ("AKIAIOSFODNN7EXAMPLE", ["AKIAIOSFODNN7EXAMPLE"]),
        ("ghp_" + "a1B2" * 9, ["ghp_" + "a1B2" * 9]),
        (f"my key is {RANDOM_KEY}", [RANDOM_KEY]),
        (
            "aws secret wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
            ["wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"],
        ),
        # incorrect
        (f"commit {RANDOM_KEY}", []),  # random, but no word such as key or token
        ("the key is under the mat", []),
        # tricky
        (f"https://example.com/reset?token={RANDOM_KEY}&id=5", [RANDOM_KEY]),
        ("duplicate key in fk_orders_customer_id_2", []),  # long, but not random
        ("get a key at https://docs.example.com/v2/getting-started", []),
    ],
)
def test_api_key(text: str, expected: list[str]) -> None:
    assert found("API_KEY", text) == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        # correct
        ("password is Rocky@123", ["Rocky@123"]),
        ("pwd: rocky", ["rocky"]),
        ("password hai rocky", ["rocky"]),
        # incorrect
        ("I forgot my password", []),
        ("my password is wrong", []),
        ("password kya hai", []),
        ("a password-protected file", []),
        ("2024 pass-out", []),
        # tricky
        ("mera password rocky hai", ["rocky"]),
        ("wifi password Rocky@123", ["Rocky@123"]),
        ("pasword: rocky,", ["rocky"]),
        ('password is "my dog 123".', ["my dog 123"]),
        ("password for priya@example.com is Rocky1", ["Rocky1"]),
        ("password: password is rocky", ["password", "rocky"]),
        ("**Password:** rocky", ["rocky"]),
        ("Password (temporary): rocky", ["rocky"]),
        ("DB_PASSWORD=rocky", ["rocky"]),
        ("password for my new gmail account is rocky", ["rocky"]),
        ("the password to my laptop is rocky", ["rocky"]),
        ("password for gmail: rocky", ["rocky"]),
        ("password for my wifi is 9876543210", ["9876543210"]),
        ("forgot password priya@example.com", []),  # an email address, not a password
        ("I forgot the password for gmail and my number is 9876543210", []),
        ("I forgot the password for gmail and phone is 9876543210", []),
        ("I forgot the password for my email: priya@example.com", []),
        ("send the password to 9876543210", []),
        ("I forgot my password\n9876543210 is my number", []),
        ("rocky123 mera password hai\n9876543210 mera number hai", ["rocky123"]),
        ("changed password to Rocky@123 my number is +91 9876543210", ["Rocky@123"]),
        ("changed password to Rocky@123 id:0091 9876543210", ["Rocky@123"]),
        ("changed my password to 123456", ["123456"]),
        ("my password is now rocky", ["rocky"]),
        ("mera password ye hai: rocky", ["rocky"]),
        ("the password 'changeme' is old", ["changeme"]),
        ("laptop password(1122) mat bhoolna", ["1122"]),
        ("password -> rocky, pin wahi", ["rocky"]),
        ("password → rocky", ["rocky"]),
        ("my password is about to expire", []),
        ("her password is 'wrong'", ["wrong"]),  # in quotes, so it is a value
    ],
)
def test_password(text: str, expected: list[str]) -> None:
    assert found("PASSWORD", text) == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        # correct
        ("rocky is my password", ["rocky"]),
        ("use rocky as the wifi password", ["rocky"]),
        ("rocky mera password hai", ["rocky"]),
        ("My username is priya and 123456 is my password.", ["123456"]),
        # incorrect
        ("The problem is my password", []),
        ("What is my password?", []),
        ("Bitwarden is my password manager", []),
        ("sir mera password galat hai", []),
    ],
)
def test_password_before_the_word(text: str, expected: list[str]) -> None:
    assert found("PASSWORD", text) == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        # correct
        ("Is Rocky@123 a good password?", ["Rocky@123"]),
        ("password kal change kiya, ab rocky123 hai", ["rocky123"]),
        ("my password was rocky123 or rocky124", ["rocky123", "rocky124"]),
        ("my pw is rocky123", ["rocky123"]),
        ("the password I use is xK9mP2vL", ["xK9mP2vL"]),  # made by a password manager
        ("I typed LdVN03$-wfN but it says wrong password", ["LdVN03$-wfN"]),
        ("login: admin / Password@123", ["Password@123"]),
        # incorrect
        ("Rocky@123 has a nice ring to it", []),  # nothing about a password
        ("How do I reset my Windows11 password?", []),
        ("iPhone15 is asking for my password", []),
        ("Ticket INC0012345: password reset not working", []),
        ("Does my Office365 password expire?", []),
        ("Is SHA256 good for password hashing?", []),
        # tricky
        ("My username is priya123, I forgot my password", []),
        ("DM @priya_123 for the password", []),
        ("I need the password of statement2024.pdf", []),
        ("Reset your password at https://example.com/reset?id=5&user=2", []),
        # The same password again, far away from the word.
        ("password is Tiger@99." + " blah" * 20 + " Tiger@99 fails", ["Tiger@99", "Tiger@99"]),
    ],
)
def test_password_that_stands_out_near_the_word(text: str, expected: list[str]) -> None:
    assert found("PASSWORD", text) == expected


@pytest.mark.parametrize(
    "text",
    [
        'password = input("Enter password: ")',
        "password VARCHAR(255) NOT NULL",
        "$password = $_POST['password'];",
        "if password == confirm_password:",
        "if (password === confirmPassword) {",
        "POSTGRES_PASSWORD=${DB_PASSWORD}",
        "def check_password(password): return True",
        '<label for="password">Password</label>',
    ],
)
def test_program_code_is_left_alone(text: str) -> None:
    assert detect(text) == []


@pytest.mark.parametrize(
    "text",
    [
        "Order 4512367890 has shipped",
        "Order #12345 cost Rs 1,50,000",
        "UPI reference 234567890123",
        "Amazon order 408-7654321-9876543",
        "PIN code 600001",
        "Meet on 22-12-2024 at 10:30",
        "Python 3.12.16, timestamp 1734856800",
        "I have 2 cats and 3 dogs",
    ],
)
def test_normal_text_is_left_alone(text: str) -> None:
    assert detect(text) == []


def test_overlap_keeps_the_more_confident_match() -> None:
    long_but_unsure = Match("PHONE", 0, 10, 0.85, "x")
    short_but_sure = Match("IFSC", 5, 8, 0.9, "x")
    assert drop_overlaps("x" * 10, [long_but_unsure, short_but_sure]) == [short_but_sure]


def test_overlap_tie_keeps_the_longer_match() -> None:
    shorter, longer = Match("PAN", 0, 5, 0.9, "x"), Match("UPI", 0, 9, 0.9, "x")
    assert drop_overlaps("x" * 10, [shorter, longer]) == [longer]


def test_matches_that_only_touch_are_both_kept() -> None:
    first, second = Match("PAN", 0, 5, 0.9, "x"), Match("UPI", 5, 9, 0.8, "x")
    assert drop_overlaps("x" * 10, [second, first]) == [first, second]


@pytest.mark.parametrize(
    "text, hidden",
    [
        # Two phone numbers with a wide gap: the middle must not count as a number of its own.
        ("98765 67890 - 91234 56789", ["98765 67890", "91234 56789"]),
        # A UPI ID typed with a space inside its phone number: the first half is hidden too.
        ("pay 98765 43210@ybl", ["98765", "43210@ybl"]),
        # Another number right before a phone number.
        ("room 67890 98765 43210", ["67890 98765", "43210"]),
        # A short leftover such as "10" says nothing about anyone, so it stays readable.
        ("Aadhaar mobile 9876543210 10 days ago", ["9876543210"]),
    ],
)
def test_no_part_of_a_number_is_left_visible(text: str, hidden: list[str]) -> None:
    assert [text[m.start : m.end] for m in detect(text)] == hidden


@pytest.mark.parametrize(
    "piece", ["password-", "9 ", "a@b.", "eyJ-", "key a1", "a1@b2 password ", "x is my password. "]
)
def test_long_hostile_text_does_not_freeze_the_detector(piece: str) -> None:
    text = piece * (5000 // len(piece))
    started = time.perf_counter()
    detect(text)
    assert time.perf_counter() - started < 2  # normally well under 0.1 seconds
