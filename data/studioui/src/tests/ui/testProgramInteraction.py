import random

import pytest

from src.pages.ui.basePage import BasePage
from src.tests.ui.test_base import TestBase
from src.pages.ui.homePage import HomePage


class TestProgramInteractionNew(TestBase):

    """ This test validates the message generate when user submits a sas program """
    @pytest.mark.smoke
    def test_program_interaction(self):
        PRG_BASELINE_FILE_NAME = "Program_Baseline.sas"
        random_number = random.randint(1000, 9999)
        PRG_BASELINE_FILE_NAME1_EXT = f"Program_Baseline_{random_number}.sas"
        
        home_page = HomePage(self.page)
        # Click on Server Files and Folder
        home_page.select_pane(home_page.SERVER_FILES_AND_FOLDERS)
        # Expand files section
        home_page.expand_files_section()
        # Click on provided 'baseline1' folder
        home_page.open_folder(self.BASELINE_FOLDER_NAME)
        # Close all open tabs
        home_page.close_all_open_tabs()
        # Click on 'Program_Baseline.sas' file
        home_page.double_click(PRG_BASELINE_FILE_NAME)
        # Execute the 'Program_Baseline.sas' script
        home_page.execute_sas_program()
        # Create new SAS Program with modified script
        home_page.modify_sas_program()
        # save new file as 'Program_Baseline1.sas' script
        home_page.save_sas_program(self.BASELINE_FOLDER_NAME,PRG_BASELINE_FILE_NAME1_EXT)


