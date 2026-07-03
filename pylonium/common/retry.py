"""Retry decorators for flaky Selenium interactions."""

import functools
import logging
from time import sleep, time
from typing import Callable, TypeVar, Any

from pylonium.common.logger import setup_logging

F = TypeVar('F', bound=Callable[..., Any])


def retry_with_counts(retry_count: int = 5, delay: float = 0.5,
                      msg: str = 'Failed with error') -> Callable[[Any], Any]:
    """Retry a function a fixed number of times with a fixed delay.

    The wrapped function is retried while it raises an exception or
    returns a falsy value. The last attempt's exception (if any) is
    re-raised once ``retry_count`` is exhausted.

    Args:
        retry_count: Maximum number of attempts.
        delay: Seconds to sleep between attempts.
        msg: Prefix used in the retry log message.

    Returns:
        A decorator that applies the retry behavior to a function.
    """
    def decorator(func: F) -> Any:
        @functools.wraps(func)
        def wrapper(*args: str, **kwargs: int) -> Any:
            setup_logging()
            logger = logging.getLogger(func.__name__)
            for i in range(retry_count):
                try:
                    result = func(*args, **kwargs)
                    if result:
                        return result
                except Exception as e:
                    if i == retry_count - 1:
                        raise
                    logger.error('%s %r, trying again', msg, e)
                sleep(delay)
            return result

        return wrapper

    return decorator


def retry(timeout: int = 30, polling_interval: int = 500,
          msg: str = 'Failed with error') -> Callable[[Any], Any]:
    """Retry a function on a polling interval until it succeeds or times out.

    The wrapped function is called repeatedly until it returns a truthy
    value or ``timeout`` seconds elapse. The wrapped function is expected
    to return ``True``/a value on success; returning ``None``/``False`` or
    raising on the final attempt results in an exception being raised.

    Args:
        timeout: Total time budget in seconds before giving up.
        polling_interval: Time in milliseconds between attempts.
        msg: Prefix used in the retry log message.

    Returns:
        A decorator that applies the polling-retry behavior to a function.
    """
    def decorator(func: F) -> Any:
        @functools.wraps(func)
        def wrapper(*args: str, **kwargs: int) -> Any:
            # global result
            result = None
            setup_logging()
            logger = logging.getLogger(func.__name__)
            delay_in_secs = polling_interval / 1000
            max_time = time() + timeout
            error_found = None
            while time() < max_time:
                start_time = time()
                try:
                    result = func(*args, **kwargs)
                    if result:
                        return result
                except Exception as e:
                    logger.debug('%s %r retrying ,', msg, error_found)
                    error_found = e
                end_time = time()
                execution_time = end_time - start_time

                if delay_in_secs > execution_time:
                    sleep(delay_in_secs - execution_time)

            if error_found:
                logger.debug('%s last attempt failed for %r: ', msg, error_found)
                raise error_found
            if result is None:
                logger.debug('%s last attempt failed as method is returning None ', msg)
                raise ValueError("return type should not be None")
            if result is False:
                logger.debug('%s last attempt failed as method is returning False ', msg)
                raise ValueError('return type should not be False')
            if result is not True:
                raise Exception

        return wrapper

    return decorator
