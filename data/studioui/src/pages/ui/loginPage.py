import allure
from playui.util.loggerUtils import Log
from playui.helper.actions import Actions


class LoginPage:

    USER_NAME = '#username'
    PASSWORD = "#password"
    BUTTON_SUBMIT = "button[type='submit']"
    TITLE_PAGE = "//*[text()='SAS® Logon Manager']"

    def __init__(self, page):
        self.page = page
        self.action = Actions(page)

    @allure.step("wait to load sas studio page")
    def wait_to_load_base_page(self):
        Log.loggen(self.__class__.__name__).info("wait to load sas studio page")
        self.action.get_text(self.TITLE_PAGE)
        return self   
    
    @allure.step("enter user name")
    def enter_user_name(self, user_name):
        Log.loggen(self.__class__.__name__).info("Enter user name")
        self.action.fill(self.USER_NAME, user_name)

    @allure.step("enter password")
    def enter_password(self, password):
        Log.loggen(self.__class__.__name__).info("Enter password")
        self.action.fill(self.PASSWORD, password)

    @allure.step("click on submit button")
    def click_on_submit_button(self):
        Log.loggen(self.__class__.__name__).info("click on submit button")
        self.action.click(self.BUTTON_SUBMIT)
