"""Test API."""

import random
from cmath import e
from datetime import datetime
from os import getenv
from pathlib import Path

import pytest
from pydantic import SecretStr

from babylab import api
from tests import conftest

IS_GIHTUB_ACTIONS = getenv("GITHUB_ACTIONS") == "true"


class TestApiKey:
    def test_get_api_key(self):
        """Test get_api_key."""
        token = api.get_api_key()
        assert token
        assert isinstance(token, SecretStr)

    def test_get_api_key_path(self, monkeypatch, tmp_path):
        """Test get_api_key with custom path."""
        key = "TEST_KEY"
        monkeypatch.setenv(key, "testkey")

        token = api.get_api_key(name=key)

        assert token is not None
        assert isinstance(token, SecretStr)
        assert token.get_secret_value() == "testkey"

    def test_get_api_key_path_exception(self):
        """Test get_api_key with custom path."""
        with pytest.raises(api.MissingEnvFile):
            api.get_api_key(path="bad_path")

    def test_get_api_key_name(self):
        """Test get_api_key with custom name."""
        token = api.get_api_key(name="TEST_KEY")
        assert token.get_secret_value() == "testkey"

    def test_get_api_key_name_exception(self):
        """Test get_api_key with bad custom path."""

        with pytest.raises(api.MissingEnvToken):
            api.get_api_key(name="bad_key")

    def test_get_api_exception(self, monkeypatch):
        """Test get_api_key with bad custom name."""

        monkeypatch.setenv("BAD_KEY", "BaD_tOKEN!?@")

        with pytest.raises(api.BadToken):
            api.get_api_key(name="BAD_KEY")


class TestRedCapVersion:
    def test_redcap_version(self):
        """Test ``redcap_version``."""
        version = api.get_redcap_version()
        assert version
        assert isinstance(version, str)
        assert len(version.split(".")) == 3


class TestIDgetters:
    def test_get_next_id(self, records):
        all_id = list(records.participants.records.keys())
        next_id = api.get_next_id()
        assert next_id
        assert next_id not in all_id
        assert next_id == str(int(all_id[-1]) + 1)

    def test_get_last_id(self, records):
        all_id = list(records.participants.records.keys())
        next_id = api.get_last_id()
        assert next_id
        assert next_id in all_id
        assert next_id == all_id[-1]


class TestDateParsing:
    def test_dt_to_str(self):
        """Test ``test_datetimes_to_str`` function."""
        data = {
            "date_now": datetime(2024, 10, 24, 8, 48, 34, 685496),
            "date_today": datetime(2024, 10, 24, 8, 48),
            "date_str": "2024-05-12T5:12",
        }
        result = api.dt_to_str(data)
        assert result["date_now"] == "2024-10-24T08:48:34.685496"
        assert result["date_today"] == "2024-10-24T08:48:00"
        assert result["date_str"] == data["date_str"]

    def test_str_to_dt(self):
        """Test ``test_datetimes_to_str`` function."""
        data = {
            "date_now": "2024-05-12 05:34:15",
            "date_today": "2024-05-12 05:34",
        }
        result = api.str_to_dt(data)
        assert result["date_now"] == datetime(2024, 5, 12, 5, 34, 15)
        assert result["date_today"] == datetime(2024, 5, 12, 5, 34)

    def test_parse_str_date(self):
        """Test parse_str_date."""
        hms = datetime(2025, 5, 2, 9, 10, 10)
        hm = datetime(2025, 5, 2, 9, 10)
        assert api.parse_str_date("2025-05-02T09:10:10") == hms
        assert api.parse_str_date("2025-05-02 09:10:10") == hms
        assert api.parse_str_date("2025-05-02 09:10") == hm
        assert api.parse_str_date("2025/05/02T09:10:10") == hms
        assert api.parse_str_date("2025/05/02 09:10:10") == hms
        assert api.parse_str_date("2025/05/02 09:10") == hm


class TestDataDict:
    def test_get_data_dict(self):
        """Test ``get_records``."""
        data_dict = api.get_data_dict()
        assert isinstance(data_dict, dict)
        assert all(isinstance(v, dict) for v in data_dict.values())


class TestMakeID:
    def test_make_id(self):
        """Test ``make_id``"""
        assert api.make_id(1, 2) == "1:2"
        assert api.make_id(1) == "1"
        assert api.make_id("1", "2") == "1:2"
        assert api.make_id("1") == "1"
        with pytest.raises(ValueError):
            api.make_id(1, "a")
        with pytest.raises(ValueError):
            api.make_id(1, "1 ")
        with pytest.raises(ValueError):
            api.make_id("a")
        with pytest.raises(ValueError):
            api.make_id("1 ")
        with pytest.raises(ValueError):
            api.make_id("1:1")


class TestGetRecords:
    def test_get_records(self):
        """Test ``get_records``."""
        records = api.get_records()
        assert isinstance(records, list)
        assert all(isinstance(r, dict) for r in records)


class TestAddRecord:
    def test_add_participant(self, ppt_record):
        """Test adding, modifying, and deleting participants."""

        rid = ppt_record["record_id"]
        api.add_participant(ppt_record)
        assert isinstance(api.get_participant(rid), api.Participant)

        old_val = ppt_record["participant_apgar1"]
        new_val = int(old_val) + 1 if old_val != 10 else 1
        ppt_record["participant_apgar1"] = new_val
        api.add_participant(ppt_record, modifying=True)
        new_record = api.get_participant(rid)
        assert new_record.data["apgar1"] == new_val

    def test_add_appointment(self, data_dict):
        """Test adding, modifying, and deleting appointments."""
        n = random.randint(1, 3)
        for _ in range(n):
            apt_record = conftest.create_record_apt()
            api.add_appointment(apt_record)
            rid = api.make_id(
                apt_record["record_id"], apt_record["redcap_repeat_instance"]
            )
            assert isinstance(api.get_appointment(rid), api.Appointment)

            old_val = apt_record["appointment_status"]
            new_val = "1" if old_val != "1" else "1"
            apt_record["appointment_status"] = new_val
            api.add_appointment(apt_record)
            new_record = api.get_appointment(rid)
            new_val_label = data_dict["appointment_status"][new_val]
            assert new_record.data["status"] == new_val_label

    def test_add_questionnaire(self, data_dict, que_record):
        """Test adding, modifying, and deleting questionnaires."""
        api.add_questionnaire(que_record)
        rid = api.make_id(que_record["record_id"], que_record["redcap_repeat_instance"])
        assert isinstance(api.get_questionnaire(rid), api.Questionnaire)

        old_val = que_record["language_lang1"]
        new_val = str(1 if old_val == "0" else 0)
        que_record["language_lang1"] = new_val
        api.add_questionnaire(que_record)
        new_record = api.get_questionnaire(rid)
        new_val_label = data_dict["language_lang1"][new_val]
        assert new_record.data["lang1"] == new_val_label


class TestGetAge:
    def test_get_age(self):
        """Test ``get_age``"""
        ts = datetime(2024, 5, 1, 3, 4)
        ts_new = datetime(2025, 1, 4, 1, 2)
        age = (5, 5)

        # when only birth date is provided
        assert isinstance(api.get_age(age, ts), tuple)
        assert all(isinstance(d, int) for d in api.get_age(age, ts))
        assert len(api.get_age(age, ts)) == 2

        # when birth date AND ts_new are provided
        assert isinstance(api.get_age(age, ts, ts_new=ts_new), tuple)
        assert all(isinstance(d, int) for d in api.get_age(age, ts, ts_new))
        assert len(api.get_age(age, ts, ts_new)) == 2

        assert api.get_age(age, ts, ts_new) == (13, 7)

        assert all(d > 0 for d in api.get_age(age, ts, ts_new))
        with pytest.raises(api.BadAgeFormat):
            api.get_age(age="5, 4", ts=ts)  # ty: ignore[invalid-argument-type]
