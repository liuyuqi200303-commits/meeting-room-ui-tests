# 晴窗 · 会议室预约自动化测试

[![Regression](https://github.com/liuyuqi200303-commits/meeting-room-ui-tests/actions/workflows/tests.yml/badge.svg)](https://github.com/liuyuqi200303-commits/meeting-room-ui-tests/actions/workflows/tests.yml)

员工发起预约，主管或管理员审批，第二位员工尝试预约同一时段。56 条 Selenium 用例验证实际浏览器交互，另有 14 条 Flask 请求测试验证管理操作的服务端权限。共 70 条。

**快速演示**　安装依赖后运行 `python app.py`，打开 http://127.0.0.1:5000 。员工账号 demo、guest，部门主管 manager，管理员 admin，演示密码均为 room123。手动演示使用 rooms.db，自动测试另建临时库。首页是 Flask 模板，请通过服务访问。

[回归快照](https://liuyuqi200303-commits.github.io/meeting-room-ui-tests/)　·　[持续集成与报告下载](https://github.com/liuyuqi200303-commits/meeting-room-ui-tests/actions)

![主管工作台展示待审批、已通过与已拒绝的演示记录](assets/dashboard.png)

## 一键启动演示

```bash
docker compose up --build -d --wait
```

打开 http://127.0.0.1:5082 ，使用 demo 提交预约，退出后用 manager 审批，再切换到 guest 尝试同一时段。演示密码为 room123。数据仅保存在容器内，运行 `docker compose down` 会移除演示容器及数据。

| 账号 | 可执行操作 |
|---|---|
| demo、guest | 预约、查找及取消自己的记录 |
| manager | 审批和检索团队预约，无权维护会议室 |
| admin | 审批及会议室增删改查 |

[页面对象](pages/) 拆分为 BasePage、LoginPage、BookingPage 和 AdminPage。工作台提供审批统计、关键词和房间组合筛选。[角色测试](test_manager.py) 覆盖跨账号审批、重复提交、数据库核对和权限限制。

## 运行回归

使用 Python 3.12 和 Chrome。建议在独立的虚拟环境中运行。

```bash
python -m pip install -r requirements.txt
python -m pytest -q --clean-alluredir --junitxml=artifacts/results.xml
python export_cases.py
npx --yes allure-commandline@2.46.1 generate artifacts/allure-results --single-file -o artifacts/report --clean
```

最后一步需要 Node.js 与 Java 17。打开 `artifacts/report/index.html` 查看报告。Excel 用例表位于 `artifacts/cases.xlsx`，从本次 JUnit XML 和 [预期行为](checks.txt) 生成。日志见 `artifacts/run.log`。也可在 Actions 下载每次构建的结果包。

设置环境变量 `BROWSER=edge` 可切换到 Edge。Selenium 默认自动匹配浏览器驱动，也可用 `SE_CHROMEDRIVER` 或 `SE_EDGEDRIVER` 指定路径。失败截图附在 Allure 用例中。

执行 `python report.py artifacts/results.xml --environment chrome-sqlite` 可以重建 docs 下的静态摘要。仅导出白名单场景与统计数，原始参数和日志不写入网页。

## 结构与数据流

```mermaid
flowchart LR
  Tests[Pytest] --> POM[Workspace / Page Objects]
  POM --> Browser[Chrome / Edge]
  Browser --> App[Flask]
  Tests -->|角色权限断言| App
  App --> DB[(SQLite / MySQL)]
  Tests --> Reports[Allure / JUnit / Excel]
```

默认使用 SQLite。切换 MySQL 8 时，请仅使用独立测试实例，设置 QA_MYSQL_PORT、QA_MYSQL_USER、QA_MYSQL_PASSWORD。连接固定指向 127.0.0.1。账号需要创建和删除测试库的权限，每个用例只操作自己创建的随机 qa_ 库。不要连接生产库。

## 测试计划与验收

- 每条用例启动独立服务，浏览器会话复用，服务密钥独立。先验证登录、退出和管理权限，再测会议室生命周期与审批。
- 待审批和已通过都占用时段。已有 10–12 时预约，11–13 时应冲突，12–13 时允许提交。拒绝或取消后应释放时段。
- 以预约列表、跨用户可见性、弹窗操作和刷新后状态为验收条件。运行 `python -m pytest -v -k review` 观察两位员工与审批人之间的审批链路。

## 回归记录与面试复盘

[本地执行汇总](results.txt) · [用例和预期结果](checks.txt)

**UI-01 · 已修复**　改名或审批提交后立即读取页面，Chrome 偶发旧元素失效。改为在提交前标记当前文档，等待新文档完成加载后重新定位，避免读取旧页面。

**UI-02 · 已修复**　Edge 在轮询旧按钮状态时曾报告节点不属于当前文档。改为检测文档切换后，重新执行全套用例，结果见汇总。

**UI-03 · 已修复**　主管搜索“通过”会误匹配待审批记录的操作按钮。现只检索数据列。用例在审批前检查零匹配，随后审批，再验证结果与数据库一致。

**为什么还要请求级测试？** 隐藏按钮只能说明页面没有展示入口。角色测试还会核对未登录请求返回 401、员工请求返回 403。本项目只用于本机练习，不包含真实企业认证。
