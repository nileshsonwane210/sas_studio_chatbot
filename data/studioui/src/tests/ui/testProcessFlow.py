from src.pages.ui.basePage import BasePage
from src.tests.ui.test_base import TestBase
from src.pages.ui.homePage import HomePage

class TestProcessFlow(TestBase):

    """ the user perform process process flow scenario and perform few validation. 
        Also, werify status for Sub-flow #1, Error, PrintClass and Import Data nodes """
    def test_process_flow(self):
        PF_FILE_NAME = "PF_Baseline_11Jun15.cpf"
        BASELINE_FOLDER_NAME = "baseline1"

        home_page = HomePage(self.page)
        # Click on Server Files and Folder
        home_page.select_pane(home_page.SERVER_FILES_AND_FOLDERS)
        # Expand files section
        home_page.expand_files_section()
        # Click on provided 'baseline1' folder
        home_page.open_folder(BASELINE_FOLDER_NAME)
        # Click on 'PF_Baseline_11Jun15.cpf' file
        home_page.double_click(PF_FILE_NAME)
        # Change perspective to Visual Programmer
        home_page.change_perspective_to_visual_Programmer()
        # Click on 'PF_Baseline_11Jun15.cpf' file
        home_page.click_PF_Baseline()
        # Verify status for Sub-flow #1, Error, PrintClass and Import Data nodes
        subflowStatus = home_page.get_PF_Node_status("Sub-flow #1")
        assert "/resources/js/custom/gfx/resources/images/ErrorStatus.png" in subflowStatus
        errorStatus = home_page.get_PF_Node_status("Error")
        assert "/resources/js/custom/gfx/resources/images/Blank16.gif" in errorStatus
        printClassStatus = home_page.get_PF_Node_status("PrintClass")
        assert "/resources/js/custom/gfx/resources/images/Blank16.gif" in printClassStatus
        importDataStatus = home_page.get_PF_Node_status("Import Data")
        assert "/resources/js/custom/gfx/resources/images/ErrorStatus.png" in importDataStatus
        # Click on Summary Stat Node
        home_page.click_on_summary_stat()
        # assert whether result container is open or not.
        assert home_page.is_result_container_open() == False
        # perform remaining process flow steps
        home_page.perform_process_flow_steps()
        # assert whether result container is open or not.
        assert home_page.is_result_container_open() == False
