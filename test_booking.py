from pathlib import Path
import pytest
from selenium import webdriver
from pages import BookingPage


@pytest.fixture(scope="session")
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1300,900")
    browser = webdriver.Chrome(options=options)
    yield browser
    browser.quit()


@pytest.fixture
def page(driver):
    driver.get(Path(__file__).with_name("index.html").as_uri())
    return BookingPage(driver)


@pytest.fixture
def desk(page):
    page.login()
    assert page.field("desk").is_displayed()
    return page


@pytest.mark.parametrize("user,pwd,msg", [
    ("", "room123", "请填写账号和密码"),
    ("demo", "", "请填写账号和密码"),
    ("guest", "room123", "账号或密码错误"),
    ("demo", "wrong", "账号或密码错误")])
def test_login_error(page, user, pwd, msg):
    page.login(user, pwd)
    assert page.field("msg").text == msg
    assert page.field("login").is_displayed()


@pytest.mark.parametrize("start,end", [(10,10), (12,10)])
def test_invalid_range(desk, start, end):
    assert desk.book(start, end) == "结束时间必须晚于开始时间"
    assert not desk.rows()


@pytest.mark.parametrize("start,end", [(10,12), (9,11), (11,13), (9,13), (10,11)])
def test_overlap(desk, start, end):
    assert desk.book() == "预约成功"
    before = desk.rows()
    assert len(before) == 1 and "10:00–12:00" in before[0]
    assert desk.book(start, end) == "该时段已被预约"
    assert desk.rows() == before


@pytest.mark.parametrize("start,end,room,day", [
    (9,10,0,0), (12,13,0,0), (10,12,1,0), (10,12,0,1)])
def test_allowed(desk, start, end, room, day):
    assert desk.book() == "预约成功"
    assert desk.book(start, end, room, day) == "预约成功"
    rows = desk.rows()
    assert len(rows) == 2 and rows[0] != rows[1]
    assert f"{start:02}:00–{end:02}:00" in rows[1]


def test_filter(desk):
    desk.book()
    desk.book(room=1)
    for index, name in [(1, "南风厅"), (2, "青松厅")]:
        desk.choose("filter", index)
        assert len(desk.rows()) == 1 and name in desk.rows()[0]
    desk.choose("filter", 0)
    assert len(desk.rows()) == 2


def test_cancel_and_rebook(desk):
    desk.book()
    before = desk.rows()
    desk.cancel(False)
    assert desk.rows() == before
    desk.cancel(True)
    assert desk.field("list").text == "暂无预约"
    assert desk.book() == "预约成功"
    assert desk.rows() == before
