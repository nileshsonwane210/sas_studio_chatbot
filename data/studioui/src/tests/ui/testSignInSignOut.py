from src.pages.ui.basePage import BasePage
from src.tests.ui.test_base import TestBase
from src.pages.ui.homePage import HomePage

class TestSignInSignOut(TestBase):

    """ the user perform signout action and perform few validation i.e. verify confirmation dialogue, Sign out message and 
    Logon Manager title """
    def test_signin_signout(self):
        home_page = HomePage(self.page)
        #Click on sign out button
        home_page.sign_out()
        #Verify that confirmation dialogue is visible
        assert home_page.is_confirmation_dialogue_visible()
        #Click on yes button
        home_page.confirm_dialogue_yes_button()
        #Verify that 'You have signed out.' message is displayed.
        signout_message = home_page.get_sign_out_message()
        assert signout_message == "You have signed out."
        #Press back key on browser
        home_page.press_back_key()
        #Verify page title is 'SAS® Logon Manager'
        page_title = home_page.get_logon_manager_title()
        assert page_title == "SAS® Logon Manager"