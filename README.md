# 晴窗 · 会议室预约 Web UI 自动化测试

双击 index.html 即可体验。演示账号 demo，密码 room123。数据仅保存在页面内存中，刷新重置。本项目仅验证浏览器交互，不涉及真实身份认证、多人同步或数据库。

## 运行
安装 Python 3.12 和 Chrome 后，在解压目录运行

    python -m pip install -r requirements.txt
    python -m pytest -v

首次启动时 Selenium Manager 可能需要联网获取 ChromeDriver。若下载超时，可通过环境变量 SE_CHROMEDRIVER 指向与 Chrome 匹配的 chromedriver.exe 完整路径。
要观察操作过程，注释掉 test_booking.py 中包含 --headless=new 的那一行。

## 测试设计
pages.py 封装登录、下拉选择、预约、列表读取、确认框处理。test_booking.py 复用浏览器，每个用例重新加载页面。
- 异常登录 4 条。正常登录通过 desk Fixture 检查。
- 非法起止时间 2 条，时段冲突 5 条，允许预约 4 条。
- 会议室筛选 1 条，取消确认及重新预约 1 条。

## 演示步骤
在南风厅预约明天 10 点到 12 点，之后预约 11 点到 13 点，检查冲突提示以及原记录是否保持不变。将开始时间改为 12 点，再次提交，应有两条相邻记录。
可自行扩展筛选后取消的场景，验证取消青松厅的记录不会删除南风厅同一时段的预约。
