"""Shared pytest fixtures and hooks for the pylonium test suite.

Provides a class-scoped ``Browser`` fixture pointed at the local
``testpage.html`` fixture page, and a pytest-html hook that attaches a
screenshot plus page source to the report for any failed/xfailed test.
"""

import os
import time
from pathlib import Path

import pytest

from pylonium.browser.browser import Browser

DIR_PATH = str(Path(__file__).parent.absolute())
TEST_PAGE_URL = DIR_PATH + "\\testpage.html"



@pytest.fixture(scope="class")
def one_time_setup_and_teardown(request):
    """Launch one Browser per test class, exposing it as ``self.browser``/``self.driver``.

    Navigates to the local ``testpage.html`` fixture page before yielding,
    and quits the driver once every test in the class has run.
    """
    global BROWSER
    BROWSER = Browser(implicit_wait=0, url=TEST_PAGE_URL)
    if request.cls is not None:
        request.cls.browser = BROWSER
        request.cls.driver = BROWSER.driver
    yield
    BROWSER.quit_driver()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item):
    """Attach a screenshot and page-source dump to the HTML report on failure."""
    pytest_html = item.config.pluginmanager.getplugin("html")
    outcome = yield
    report = outcome.get_result()
    extra = getattr(report, "extra", [])
    if report.when in ('call', 'setup', 'teardown'):
        xfail = hasattr(report, "wasxfail")
        if (report.skipped and xfail) or (report.failed and not xfail):
            report_directory = os.path.dirname(item.config.option.htmlpath)
            if not os.path.exists(report_directory):
                os.makedirs(report_directory)
            file_name = report.nodeid.split(".py::")[1].replace("::", "_")
            file_sufix = "_" + str(round(time.time() * 1000))
            image = file_name + file_sufix + ".png"
            html_file = file_name + file_sufix + ".html"
            # = os.path.join(directory_path, file_name + file_sufix)
            #path = Path(report_directory)
            screen_shot = os.path.join(report_directory, image)    #Path.joinpath(report_directory, image)
            page_src = os.path.join(report_directory, html_file)
            BROWSER.save_web_page(screen_shot)
            BROWSER.save_page_source(page_src)
            if file_name:
                html = '<div><image src="%s" alt="screenshot" style="width:300px; height:200px"' \
                       'onclick="window.open(this.src)" align="right"/></div>' % image
            extra.append(pytest_html.extras.html(html))
            extra.append(pytest_html.extras.url(html_file, "Please see the full HTML page source here!"))
        report.extra = extra
