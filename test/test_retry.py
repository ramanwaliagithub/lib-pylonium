import logging
import unittest
from pathlib import Path

import pytest

from pylonium.common.logger import setup_logging
from pylonium.common.retry import retry, retry_with_counts


def get_string_length_as_int(string):
    return int(len(string))


def get_string_length_as_string(string):
    return str(len(string))


def my_function_returns_none():
    return None


def my_function_throws_exception():
    return len(True)


@pytest.mark.usefixtures()
class TestRetry():
    @pytest.fixture(autouse=True)
    def test_setup(self):
        setup_logging()
        self.logger = logging.getLogger(__name__)
        self.i = 0
        self.j = 0

    def test_retry_until_returns_true(self):
        self.logger.info("test retry until returns true")

        @retry()
        def _check():
            return get_string_length_as_int('foobar') == 6

        assert _check() is True

    def test_retry_until_returns_integer(self):
        self.logger.info("test retry until returns integer")

        @retry()
        def _check():
            return get_string_length_as_int('foobar')

        assert isinstance(_check(), int)
        assert _check() == 6

    def test_retry_until_returns_string(self):
        self.logger.info("test retry until returns string")

        @retry()
        def _check():
            return get_string_length_as_string('foobar')

        assert isinstance(_check(), str)
        assert _check() == str(6)

    def test_retry_for_none_retrun(self):
        self.logger.info("test retry for none retrun")

        @retry(timeout=5)
        def _check():
            return my_function_returns_none()

        with pytest.raises(ValueError) as context:
            _check()
            print(context)
        assert "return type should not be None" == str(context.value), "Values mismatch"

    def test_retry_for_exception(self):
        self.logger.info("test retry for exception")

        @retry(timeout=5)
        def _check():
            return my_function_throws_exception()


        with pytest.raises(TypeError) as context:
            _check()
        assert "object of type 'bool' has no len()" == str(context.value), "Values mismatch"

    def test_retry_with_counts_for_false_return(self):
        self.logger.info("test retry with counts for false return")

        @retry_with_counts(retry_count=3)
        def _check():
            self.j += 1
            return get_string_length_as_int("foobar") == 10

        assert _check() is False
        assert self.j == 3
