from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 5)

    def field(self, key):
        return self.wait.until(EC.visibility_of_element_located((By.ID, key)))

    def choose(self, key, index):
        Select(self.field(key)).select_by_index(index)

    def mark_page(self):
        self.driver.execute_script("window.pendingNavigation = true")

    def wait_page(self):
        self.wait.until(
            lambda d: d.execute_script(
                "return !window.pendingNavigation && document.readyState === 'complete'"
            )
        )

    def submit(self, button):
        self.mark_page()
        button.click()
        self.wait_page()
