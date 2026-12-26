from .base import BasePage
from selenium.webdriver.common.by import By


class AdminPage(BasePage):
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

    def decide(self, action, oid=1):
        self.submit(self.field(f"{action}-{oid}"))
