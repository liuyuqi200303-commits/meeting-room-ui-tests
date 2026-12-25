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
        self.field("enter").click()

    def choose(self, key, index):
        Select(self.field(key)).select_by_index(index)

    def book(self, start=10, end=12, room=0, day=0):
        for key, index in [("room", room), ("day", day),
                           ("start", start-9), ("end", end-9)]:
            self.choose(key, index)
        self.field("book").click()
        return self.field("msg").text

    def rows(self):
        return [e.text for e in self.driver.find_elements(By.CSS_SELECTOR, "#list article")]

    def cancel(self, confirm):
        self.driver.find_element(By.CSS_SELECTOR, "article button").click()
        alert = self.wait.until(EC.alert_is_present())
        if confirm:
            alert.accept()
        else:
            alert.dismiss()
