from src.pages.ui.basePage import BasePage
from src.tests.ui.test_base import TestBase
from src.pages.ui.homePage import HomePage



class TestSubmitBackgroundJob(TestBase):

    """ This test validates the message generate when user submits a sas program """
    def test_message_generation(self):
        SAS_PROGRAM_FILE_NAME_WITH_EXT = "Program 1.sas"
        home_page = HomePage(self.page)
        home_page.select_pane(home_page.SERVER_FILES_AND_FOLDERS)
        home_page.expand_files_section()
        home_page.expand_folder_under_Files(self.BASELINE_FOLDER_NAME)
        home_page.clear_all_previous_messages_in_status_bar()
        home_page.background_submit_sas_program_file(SAS_PROGRAM_FILE_NAME_WITH_EXT)
        home_page.open_message_dialog_box()
        assert home_page.is_msg_generated_for_program_execution(SAS_PROGRAM_FILE_NAME_WITH_EXT) == False