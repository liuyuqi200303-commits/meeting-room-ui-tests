import pytest
from app import create_app
from storage import transaction


@pytest.mark.parametrize("action", ["approve", "reject"])
@pytest.mark.parametrize("room,day", [(0, 0), (1, 3), (1, 6)])
def test_manager_review(desk, database, action, room, day):
    desk.book(room=room, day=day)
    desk.switch("manager")
    assert not desk.driver.find_elements("id", "manage")
    # Pending records have a matching button, but do not yet have this status.
    term = "通过" if action == "approve" else "拒绝"
    assert desk.search(term) == []
    assert len(desk.search("待审批")) == 1
    desk.decide(action)
    expected = "已通过" if action == "approve" else "已拒绝"
    assert len(desk.search(term)) == 1
    with transaction(database) as q:
        assert (
            q("SELECT state FROM bookings WHERE id=1").fetchone()["state"] == expected
        )
    desk.switch("demo")
    assert expected in desk.rows()[0]


@pytest.mark.parametrize("action", ["add", "rename", "delete", "book", "cancel"])
def test_manager_scope(database, action):
    client = create_app(database).test_client()
    client.post("/login", data={"user": "manager", "pwd": "room123"})
    assert client.post("/" + action, data={"id": 1, "name": "A"}).status_code == 403


@pytest.mark.parametrize(
    "term,index,n",
    [
        ("南风", 0, 1),
        ("青松", 0, 1),
        ("待审批", 0, 2),
        ("已通过", 0, 0),
        ("南风", 2, 0),
        ("青松", 2, 1),
    ],
)
def test_search(desk, term, index, n):
    desk.book()
    desk.book(room=1)
    desk.search(term)
    desk.choose("filter", index)
    assert len(desk.rows()) == n
    assert all(term in row for row in desk.rows())


@pytest.mark.parametrize("action", ["approve", "reject"])
@pytest.mark.parametrize("retry", ["approve", "reject"])
def test_review_once(database, action, retry):
    from datetime import date, timedelta

    client = create_app(database).test_client()
    client.post("/login", data={"user": "guest", "pwd": "room123"})
    client.post(
        "/book",
        data={
            "id": 1,
            "day": str(date.today() + timedelta(days=1)),
            "start": 10,
            "end": 12,
        },
    )
    client.post("/login", data={"user": "manager", "pwd": "room123"})
    assert client.post("/" + action, data={"id": 1}).status_code == 303
    assert client.post("/" + retry, data={"id": 1}).status_code == 409


def test_manager_logout(page):
    page.login("manager")
    page.submit(page.field("logout"))
    assert page.field("login").is_displayed()
