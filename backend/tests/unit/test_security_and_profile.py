from datetime import date

import pytest

from app.core.config import Settings
from app.core.security import TokenService, hash_password, verify_password
from app.domain.enums import Role
from app.domain.errors import AuthenticationError
from app.domain.profile import calculate_age, calculate_bmi


def test_password_hash_verifies_only_original_password() -> None:
    password_hash = hash_password("secret-pass")

    assert verify_password("secret-pass", password_hash)
    assert not verify_password("other-pass", password_hash)


def test_token_round_trip_keeps_user_and_role() -> None:
    tokens = TokenService(Settings(jwt_secret="test"))

    payload = tokens.decode(tokens.create(42, Role.ADMIN))

    assert (payload.user_id, payload.role) == (42, Role.ADMIN)


def test_token_signed_with_other_secret_is_rejected() -> None:
    token = TokenService(Settings(jwt_secret="one")).create(1, Role.USER)

    with pytest.raises(AuthenticationError):
        TokenService(Settings(jwt_secret="two")).decode(token)


def test_expired_token_is_rejected() -> None:
    tokens = TokenService(Settings(jwt_secret="test", jwt_expire_minutes=-1))

    with pytest.raises(AuthenticationError):
        tokens.decode(tokens.create(1, Role.USER))


@pytest.mark.parametrize(
    ("birth", "today", "expected"),
    [
        (date(2000, 6, 15), date(2020, 6, 14), 19),
        (date(2000, 6, 15), date(2020, 6, 15), 20),
    ],
)
def test_age_counts_full_years(birth: date, today: date, expected: int) -> None:
    assert calculate_age(birth, today) == expected


def test_bmi_is_rounded_to_one_decimal() -> None:
    assert calculate_bmi(70, 175) == 22.9
