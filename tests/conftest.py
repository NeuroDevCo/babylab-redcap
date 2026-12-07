"""
Fixtures for testing
"""

import os
from datetime import datetime, timedelta
from random import choice, choices
from string import ascii_lowercase, digits

import faker
import pytest

from babylab import api

IS_GIHTUB_ACTIONS = os.getenv("GITHUB_ACTIONS") == "true"
RECORDS = api.Records()
DATA_DICT = api.get_data_dict()

fake = faker.Faker()

PPT_DATE = fake.date_time_between(datetime(2024, 12, 16, 11, 13, 0), datetime.today())
APT_DATE_CREATED = fake.date_time_between(PPT_DATE, datetime.today())
APT_DATE = fake.date_time_between(
    APT_DATE_CREATED,
    APT_DATE_CREATED + timedelta(days=fake.random_digit()),
)
# print(f"{PPT_DATE.isoformat()}\n{APT_DATE_CREATED.isoformat()}\n{APT_DATE.isoformat()}")


def generate_str(n: int = 7) -> str:
    """Generate random string of ASCII characters.

    Args:
        n (int, optional): Number of characters in the string. Defaults to 7.

    Returns:
        str: Random string of characters of length ``n``.
    """
    return "".join(choices(ascii_lowercase + digits, k=n))


def generate_phone() -> str:
    """Generate random phone number (no prefix).

    Returns:
        str: Random phone number.
    """
    return "".join([str(x) for x in choices(range(9), k=9)])


def generate_email() -> str:
    """Generate random e-mail address.

    Returns:
        str: Random e-mail address.
    """
    return generate_str() + "@" + generate_str() + ".com"


def generate_lang_exp():
    """Create vector of language exposures.

    Returns:
        list[float]: Vector of language exposures that adds up to 100.
    """
    nlangs = choice(range(1, 4))
    exp = [0] * 4
    for lang in range(1, nlangs):
        exp[lang] = choice(range(100 - sum(exp)))
    exp[-1] = 100 - sum(exp[:-1])
    exp.sort(reverse=True)
    return exp


def create_record_ppt() -> dict:
    """Create a REDCap participant record.

    Returns:
        dict: A REDCap record.
    """

    return {
        "record_id": api.get_next_id(),
        "participant_date_created": PPT_DATE,
        "participant_date_updated": PPT_DATE,
        "participant_name": fake.first_name(),
        "participant_age_created_months": str(fake.random_int(0, 12)),
        "participant_age_created_days": str(fake.random_int(0, 31)),
        "participant_sex": str(fake.random_int(1, 6)),
        "participant_source": str(fake.random_int(1, 3)),
        "participant_twin": "",
        "participant_parent1_name": fake.first_name(),
        "participant_parent1_surname": fake.last_name(),
        "participant_isdropout": str(fake.random_int(0, 1)),
        "participant_email1": fake.ascii_safe_email(),
        "participant_phone1": fake.basic_phone_number(),
        "participant_parent2_name": fake.last_name(),
        "participant_parent2_surname": fake.first_name(),
        "participant_email2": fake.ascii_email(),
        "participant_phone2": fake.basic_phone_number(),
        "participant_address": fake.address().replace("\n", ", "),
        "participant_city": fake.city(),
        "participant_postcode": fake.postcode(),
        "participant_birth_type": str(fake.random_int(1, 2)),
        "participant_gest_weeks": str(fake.random_int(34, 43)),
        "participant_birth_weight": fake.random_int(2400, 4500),
        "participant_head_circumference": fake.random_int(32, 38),
        "participant_apgar1": str(fake.random_int(1, 9)),
        "participant_apgar2": str(fake.random_int(1, 9)),
        "participant_apgar3": str(fake.random_int(1, 9)),
        "participant_hearing": str(fake.random_int(1, 2)),
        "participant_diagnoses": fake.text().replace("\n", ", "),
        "participant_comments": fake.text().replace("\n", ", "),
        "participants_complete": "2",
    }


def create_record_apt() -> dict:
    """Create a REDCap appointment record.

    Returns:
        dict: A REDCap record.
    """
    ppt_id = api.get_last_id()
    study = choice(list(DATA_DICT["appointment_study"].keys()))
    status = (
        choice([1, 2, 4, 5]) if APT_DATE >= datetime.now() else choice([3, 4, 5, 6, 7])
    )
    transport = choice(list(DATA_DICT["appointment_transport"].keys()))
    ppt = api.get_participant(ppt_id)
    repeat_instance = str(len(ppt.appointments.records) + 1)
    return {
        "record_id": ppt_id,
        "redcap_repeat_instrument": "appointments",
        "redcap_repeat_instance": repeat_instance,
        "appointment_study": str(study),
        "appointment_date_created": APT_DATE_CREATED,
        "appointment_date_updated": APT_DATE_CREATED,
        "appointment_date": APT_DATE,
        "appointment_transport": str(transport),
        "appointment_taxi_address": fake.address().replace("\n", ", "),
        "appointment_taxi_isbooked": str(fake.random_int(0, 1)),
        "appointment_status": str(status),
        "appointment_comments": fake.text().replace("\n", ". "),
        "appointments_complete": "2",
    }


def create_record_que() -> dict:
    """Create a REDCap questionnaire record.

    Returns:
        dict: A REDCap record.
    """
    lang_exp = generate_lang_exp()
    ppt_id = api.get_last_id()
    ppt = api.get_participant(ppt_id)
    repeat_instance = str(len(ppt.appointments.records) + 1)

    return {
        "record_id": ppt_id,
        "redcap_repeat_instrument": "language",
        "redcap_repeat_instance": repeat_instance,
        "language_date_created": APT_DATE,
        "language_date_updated": APT_DATE,
        "language_isestimated": str(fake.random_int(0, 1)),
        "language_lang1": choice(list(DATA_DICT["language_lang1"].keys())),
        "language_lang1_exp": lang_exp[0],
        "language_lang2": choice(list(DATA_DICT["language_lang2"].keys())),
        "language_lang2_exp": lang_exp[1],
        "language_lang3": choice(list(DATA_DICT["language_lang3"].keys())),
        "language_lang3_exp": lang_exp[2],
        "language_lang4": choice(list(DATA_DICT["language_lang4"].keys())),
        "language_lang4_exp": lang_exp[3],
        "language_comments": "",
        "language_complete": "2",
    }


@pytest.fixture(scope="session")
def records():
    return RECORDS


@pytest.fixture(scope="session")
def data_dict():
    return DATA_DICT


@pytest.fixture
def ppt_record():
    return create_record_ppt()


@pytest.fixture(scope="function")
def apt_record():
    return create_record_apt()


@pytest.fixture
def que_record():
    return create_record_que()
