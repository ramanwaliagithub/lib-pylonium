"""Version resolution for the pylonium package."""

import os
import re
import subprocess

PACKAGE_NAME = 'bw-pylonium'


def version_from_git() -> str:
    """Derive a PEP 440 version string from the nearest git tag.

    Honors the ``PYLONIUM_VERSION`` environment variable as an override.
    A tag like ``v1.2.0-5-gabcdef`` (5 commits past the tag) is converted
    to ``1.2.0.5``.

    Returns:
        The resolved version string.
    """
    override = os.getenv("PYLONIUM_VERSION")
    if override:
        return override

    description = (
        subprocess.check_output(['git', 'describe', '--tags']).splitlines()[0].decode()
    )
    if '-' in description:
        digits = re.sub(r'\-(\d+).*', r'.\g<1>', description).split('.')
        return (
            '.'.join(digits[: len(digits) - 1])
            + '.0' * (3 - len(digits))
            + '.'
            + digits[-1]
        )

    return description


def version() -> str:
    """Return the installed package version.

    Reads ``version.txt`` shipped alongside this module (written at build
    time). Falls back to ``0.0.0`` if the file is not present.

    Returns:
        The package version string.
    """
    file_name = os.path.join(os.path.dirname(__file__), 'version.txt')
    if os.path.exists(file_name):
        with open(file_name) as file_obj:
            return file_obj.read().strip()
    else:
        return '0.0.0'


if __name__ == '__main__':
    print(version_from_git())
