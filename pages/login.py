from .base import BasePage


class LoginPage(BasePage):
    def login(self, user="demo", pwd="room123"):
        self.field("user").send_keys(user)
        self.field("pwd").send_keys(pwd)
        self.submit(self.field("enter"))

    def switch(self, user):
        self.submit(self.field("logout"))
        self.login(user)
        self.field("desk")
