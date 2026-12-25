import pytest
from app import create_app


@pytest.mark.parametrize("name", ["", " ", "南风厅", "青松厅", "长" * 21])
def test_reject_name(page, name):
    page.login("admin")
    expected = "名称已存在" if name.endswith("厅") else "请输入 1 到 20 个字符"
    assert page.manage("add", name=name) == expected
    assert len(page.rooms()) == 2


@pytest.mark.parametrize("name", ["A", "研发 01", "多功能厅", "云" * 20])
def test_room_lifecycle(page, name):
    page.login("admin")
    assert page.manage("add", name=name) == "已保存"
    assert page.rooms()[-1].get_attribute("value") == name
    assert page.manage("rename", name="星河厅") == "已保存"
    page.switch("demo")
    assert "星河厅" in page.field("room").text
    page.switch("admin")
    assert page.manage("delete") == "已删除"
    assert len(page.rooms()) == 2


@pytest.mark.parametrize("decision", ["approve", "reject"])
@pytest.mark.parametrize("room,day", [(0, 0), (1, 6)])
def test_review(desk, decision, room, day):
    desk.book(room=room, day=day)
    assert "待审批" in desk.rows()[0]
    desk.switch("admin")
    desk.submit(desk.field(decision + "-1"))
    desk.switch("demo")
    assert ("已通过" if decision == "approve" else "已拒绝") in desk.rows()[0]
    desk.switch("guest")
    assert not desk.rows()
    assert desk.book(room=room, day=day) == (
        "该时段已被预约" if decision == "approve" else "预约成功"
    )


@pytest.mark.parametrize("room", [0, 1])
def test_protected_room(desk, room):
    desk.book(room=room)
    desk.switch("admin")
    assert desk.manage("delete", room) == "已有预约记录，无法删除"
    assert len(desk.rooms()) == 2


@pytest.mark.parametrize("action", ["add", "delete", "rename", "approve", "reject"])
def test_role_gate(database, action):
    client = create_app(database).test_client()
    assert client.post("/" + action).status_code == 401
    client.post("/login", data={"user": "demo", "pwd": "room123"})
    assert client.post("/" + action).status_code == 403


@pytest.mark.parametrize("day", [0, 3, 6])
def test_persistence(desk, day):
    desk.book(day=day)
    before = desk.rows()
    desk.driver.refresh()
    assert len(before) == 1 and desk.rows() == before


@pytest.mark.parametrize("user", ["demo", "guest", "admin"])
def test_logout(page, user):
    page.login(user)
    page.submit(page.field("logout"))
    page.driver.refresh()
    assert page.field("login").is_displayed()


@pytest.mark.parametrize("start,end", [(9, 10), (17, 18), (9, 18), (12, 13), (10, 16)])
def test_approved_cancel(desk, start, end):
    desk.book(start, end)
    desk.switch("admin")
    desk.submit(desk.field("approve-1"))
    desk.switch("demo")
    desk.cancel(True)
    assert desk.field("list").text == "暂无预约"
    desk.switch("guest")
    assert desk.book(start, end) == "预约成功"
