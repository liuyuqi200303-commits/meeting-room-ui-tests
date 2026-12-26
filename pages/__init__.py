from .admin import AdminPage
from .booking import BookingPage
from .login import LoginPage


class Workspace(LoginPage, BookingPage, AdminPage):
    """One browser session shared across role changes."""
