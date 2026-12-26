from .base import BasePage
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


class BookingPage(BasePage):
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

    def search(self, term):
        field = self.field("keyword")
        field.clear()
        field.send_keys(term)
        return self.rows()

    def cancel(self, confirm):
        self.mark_page()
        self.driver.find_element(By.CSS_SELECTOR, "article:not([hidden]) button").click()
        alert = self.wait.until(EC.alert_is_present())
        if confirm:
            alert.accept()
            self.wait_page()
        else:
            alert.dismiss()
