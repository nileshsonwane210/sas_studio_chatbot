from src.pages.ui.basePage import BasePage
from src.tests.ui.test_base import TestBase
from src.pages.ui.homePage import HomePage
from datetime import datetime
import dateutil.parser

class TestCheckSASStudioVersion(TestBase):
    

    def test_signin_signout(self):
        home_page = HomePage(self.page)
        
        #Click on Help button, Select "About SAS Studio" menu item
        home_page.click_on_help_menu()
      
        #Verify that ABOUT SAS STUDIO dialogue is visible
        assert home_page.is_aboutsasstudio_dialogue_visible()

        #Verify that 'SAS Studio Version' message is displayed and Version is current
        ssversion_message1 = home_page.get_version_text()
        assert ssversion_message1 == "Release: 3.82 (Enterprise Edition)"
        
        # Extract the Build Date field from the display text
        ssversion_message2 = home_page.get_all_text()
        
        ssversion_message3 = ssversion_message2[11:36]
       
        
        # Function to convert string to datetime
        
        build_date = dateutil.parser.parse(ssversion_message3)
        print(build_date)
       
        print(datetime.today())

        how_old_build = datetime.today() - build_date
        print(how_old_build.days)

        if how_old_build.days >= 120:
              print("The Build is old")
        else:
              print("The Build is recent")  
        
        # The test case should fail for builds older than 120 days
        def check_how_old_build(build_old_age_in_days):
            assert build_old_age_in_days <= 120

        
        check_how_old_build(how_old_build.days)

       
       