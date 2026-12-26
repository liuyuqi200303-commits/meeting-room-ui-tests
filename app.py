import secrets
from datetime import date, timedelta
from pathlib import Path
from flask import Flask, request, session, render_template, redirect, flash, abort
from storage import transaction, lock


def create_app(path):
    app = Flask(__name__, template_folder=".")
    app.secret_key = secrets.token_bytes(32)
    with transaction(path) as q:
        q("CREATE TABLE IF NOT EXISTS mutex(n INT)")
        if not q("SELECT * FROM mutex").fetchone():
            q("INSERT INTO mutex VALUES(0)")
            q("CREATE TABLE rooms(id INTEGER PRIMARY KEY, name VARCHAR(40) UNIQUE)")
            for name in ["南风厅", "青松厅"]:
                q("INSERT INTO rooms(name) VALUES(?)", name)
            q(
                """CREATE TABLE bookings(id INTEGER PRIMARY KEY,room INT, daystr VARCHAR(10),
        start_h INT,end_h INT,owner VARCHAR(16),state VARCHAR(16))"""
            )

    def days():
        return [str(date.today() + timedelta(days=i)) for i in range(1, 8)]

    @app.get("/")
    def home():
        user = session.get("user")
        with transaction(path) as q:
            rooms = q("SELECT * FROM rooms ORDER BY id").fetchall()
            sql = "SELECT b.*,r.name FROM bookings b JOIN rooms r ON b.room=r.id WHERE state!='取消' "
            if user in ("admin", "manager"):
                rows = q(sql + "ORDER BY b.id").fetchall()
            else:
                rows = q(sql + "AND owner=? ORDER BY b.id", user).fetchall()
        return render_template(
            "index.html", user=user, rooms=rooms, rows=rows, days=days()
        )

    @app.post("/<action>")
    def post(action):
        f = request.form
        user = session.get("user")

        def done(msg):
            flash(msg)
            return redirect("/", 303)

        if action == "login":
            if not f.get("user") or not f.get("pwd"):
                return done("请填写账号和密码")
            if (
                f["user"] not in ("demo", "guest", "admin", "manager")
                or f["pwd"] != "room123"
            ):
                return done("账号或密码错误")
            session["user"] = f["user"]
            return redirect("/")
        if not user:
            abort(401)
        if action == "logout":
            session.clear()
            return redirect("/")
        rid = f.get("id", type=int)
        with transaction(path) as q:
            lock(q)
            if action == "book":
                if user in ("admin", "manager"):
                    abort(403)
                day = f.get("day")
                a, b = f.get("start", type=int), f.get("end", type=int)
                if day not in days() or a not in range(9, 19) or b not in range(9, 19):
                    abort(400)
                if a >= b:
                    return done("结束时间必须晚于开始时间")
                if not q("SELECT id FROM rooms WHERE id=?", rid).fetchone():
                    abort(404)
                if q(
                    "SELECT id FROM bookings WHERE room=? AND daystr=? AND start_h<? AND end_h>? AND state IN ('待审批','已通过')",
                    rid,
                    day,
                    b,
                    a,
                ).fetchone():
                    return done("该时段已被预约")
                q(
                    "INSERT INTO bookings(room,daystr,start_h,end_h,owner,state) VALUES(?,?,?,?,?,'待审批')",
                    rid,
                    day,
                    a,
                    b,
                    user,
                )
                return done("预约成功")
            if action == "cancel":
                if not q(
                    "UPDATE bookings SET state='取消' WHERE id=? AND owner=? AND state IN ('待审批','已通过')",
                    rid,
                    user,
                ).rowcount:
                    abort(403)
                return done("已取消预约")
            if user != "admin" and not (
                user == "manager" and action in ("approve", "reject")
            ):
                abort(403)
            if action in ("approve", "reject"):
                if not q(
                    "UPDATE bookings SET state=? WHERE id=? AND state='待审批'",
                    "已通过" if action == "approve" else "已拒绝",
                    rid,
                ).rowcount:
                    abort(409)
                return done("审批完成")
            if action == "delete":
                if q("SELECT id FROM bookings WHERE room=?", rid).fetchone():
                    return done("已有预约记录，无法删除")
                q("DELETE FROM rooms WHERE id=?", rid)
                return done("已删除")
            name = f.get("name", "").strip()
            if not 1 <= len(name) <= 20:
                return done("请输入 1 到 20 个字符")
            if q("SELECT id FROM rooms WHERE name=?", name).fetchone():
                return done("名称已存在")
            if action == "add":
                q("INSERT INTO rooms(name) VALUES(?)", name)
            elif action == "rename":
                q("UPDATE rooms SET name=? WHERE id=?", name, rid)
            else:
                abort(404)
            return done("已保存")

    return app


if __name__ == "__main__":
    create_app(Path("rooms.db")).run(host="127.0.0.1")
