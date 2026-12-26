import os, pytest, allure
from threading import Thread
from werkzeug.serving import make_server
from selenium import webdriver
from app import create_app
from storage import database
from pages import Workspace


@pytest.fixture(scope="session")
def driver():
    edge = os.getenv("BROWSER") == "edge"
    options = webdriver.EdgeOptions() if edge else webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1300,1000")
    browser = (webdriver.Edge if edge else webdriver.Chrome)(options=options)
    yield browser
    browser.quit()


@pytest.fixture
def page(driver, database):
    with make_server("127.0.0.1", 0, create_app(database), threaded=True) as server:
        t = Thread(target=server.serve_forever, args=(0.02,), daemon=True)
        t.start()
        try:
            driver.delete_all_cookies()
            driver.get(f"http://127.0.0.1:{server.server_port}/")
            yield Workspace(driver)
        finally:
            server.shutdown()
            t.join()


@pytest.fixture
def desk(page):
    page.login()
    assert page.field("desk").is_displayed()
    return page


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    result = (yield).get_result()
    if result.failed and "driver" in item.funcargs and call.when != "teardown":
        allure.attach(
            item.funcargs["driver"].get_screenshot_as_png(),
            "失败现场",
            allure.attachment_type.PNG,
        )
