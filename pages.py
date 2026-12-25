from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class BookingPage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 5)

    def field(self, key):
        return self.wait.until(EC.visibility_of_element_located((By.ID, key)))

    def login(self, user="demo", pwd="room123"):
        self.field("user").send_keys(user)
        self.field("pwd").send_keys(pwd)
        self.submit(self.field("enter"))

    def choose(self, key, index):
        Select(self.field(key)).select_by_index(index)

    def book(self, start=10, end=12, room=0, day=0):
        for key, index in [
            ("room", room),
            ("day", day),
            ("start", start - 9),
            ("end", end - 9),
        ]:
            self.choose(key, index)
        self.submit(self.field("book"))
        return self.field("msg").text

    def rows(self):
        return [
            e.text
            for e in self.driver.find_elements(By.CSS_SELECTOR, "#list article")
            if e.is_displayed()
        ]

    def cancel(self, confirm):
        self.mark_page()
        self.driver.find_element(By.CSS_SELECTOR, "article button").click()
        alert = self.wait.until(EC.alert_is_present())
        if confirm:
            alert.accept()
            self.wait_page()
        else:
            alert.dismiss()

    def switch(self, user):
        self.submit(self.field("logout"))
        self.login(user)
        self.field("desk")

    def rooms(self):
        return self.driver.find_elements(By.CSS_SELECTOR, ".roomname")

    def manage(self, action, index=-1, name=None):
        if name is not None:
            field = self.field("name") if action == "add" else self.rooms()[index]
            field.clear()
            field.send_keys(name)
        if action == "add":
            self.submit(self.field("add"))
        else:
            self.submit(self.driver.find_elements(By.CSS_SELECTOR, "." + action)[index])
        return self.field("msg").text

    def mark_page(self):
        self.driver.execute_script("window.pendingNavigation = true")

    def wait_page(self):
        self.wait.until(lambda d: d.execute_script(
            "return !window.pendingNavigation && document.readyState === 'complete'"
        ))

    def submit(self, button):
        self.mark_page()
        button.click()
        self.wait_page()
