import allure
from playui.util.loggerUtils import Log
from playui.helper.actions import Actions


class HomePage:
    SIGNOUT = '#logoffButton_label'
    SIGNOUT_CONFIRM_YES = "#decisionDialog_decision1Button_label"
    SIGNOUT_CONFIRM_DIALOGUE = "#decisionDialog"
    FILES_HOME_EXPAND_ICON = "//span[text()='Files (Home)']/../../span[@data-dojo-attach-point='expandoNode']"
    FOLDER_SHORTCUT_EXPAND_ICON = "//span[text()='Folder Shortcuts']/../../span[@data-dojo-attach-point='expandoNode']"
    CREATE_OPTION = "//td[text()='Create']"
    LIBRARY_OPTION = "//td[text()='Library']"
    LIB_REF_NAME = '#libRefName'
    CREATE_LIB_REF_OK_BTN = "#createLibRefOk"
    MY_LIBRARIES_EXPAND_ICON = "//span[text()='My Libraries']/../../span[1]"
    MSG_BUTTON_STATUS_BAR = "#statusBarMessagesButton_label"
    CLEAR_ALL_MSG_BUTTON = "//span[text()=' Clear all messages']"
    CLOSE_BUTTON_MSG_DIALOG_BOX = "//div[@id='messageDialog']//span[text()='Close']"
    RUN_BUTTON_SAS_PROGRAM = "//div[@class='dijitTabContainerTopChildWrapper dijitVisible']//span[@title='Run all or " \
                             "selected code (F3)'] "
    TEXT_SIGNOUT_MESSAGE = "//div[@class='infobox']/h3"
    TEXT_LOGON_PAGE_TITLE = "//head/title"
    BTN_PERSPECTIVE = "//span[@role='button' and @id='perspectivesDDB']"
    BTN_PF_BASELINE = "//span[@role='treeitem' and @aria-label='PF_Baseline_11Jun15.cpf']"
    BTN_BTN_PERSPECTIVE_VP = "//td[contains(text(),'Visual Programmer') and @role='presentation']"
    CURRENT_PERSPECTIVE_VP = "//span[@id='perspectivesDDB_label' and text()='Visual Programmer']"
    BTN_RUN = "//span[@role='button' and @title='Run process flow']"
    BTN_RUN_CODE = "//span[@role='button' and @title='Run all or selected code (F3)']"
    BTN_RUN_CQY = "//span[@role='button' and @title='Run (F3)']"
    TAB_FLOW = "//span[contains(text(),'FLOW')]"
    TAB_RESULTS = "//span[contains(text(),'RESULTS')]"
    ENTRY_SUMMARYSTAT = "//td[contains(text(),'Summary Statistics')]"
    BREADCRUM_PF_BASELINE = "//span[.='PF_Baseline_11Jun15']"
    ENTRY_LISTDATA = "//*[*='List Data']/following::*[name()='image'][position()=2]"
    NODE_SUBFLOW2 = "//td[contains(text(),'Sub-flow #2')]"
    RESULT_CONTAINER = "//div[contains(@class,'dijitBorderContainerPane') and contains(@widgetid,'editorTabssasSuiteTabContainer')]"
    ICON_SUB_FLOW_STATUS = "//*[*='Sub-flow #1']/following::*[name()='image'][position()=2]"
    NEW_OPTION = "//td[text()='New']"
    NEW_SAS_PROGRAM_OPTION = "//td[text()='SAS Program (F4)']"
    SAS_PROGRAM_TAB_0 = "#tabsBC_mainTabs_tablist_tabsBC_tab0"
    CURRENT_ACTIVE_PROGRAM_TAB_CODE_CONTENT = "//div[@class='textviewContent']"
    PROGRAM_BASELINE_CLOSE_BTN = "//span[contains(text(),'Program_Baseline.sas') and @role='tab']/following-sibling::span[1]"
    SAVE_PROGRAM_BUTTON_ACTIVE_TAB = "//div[@class='dijitTabPaneWrapper dijitTabContainerTop-container dijitAlignCenter']//span[@title='Save program']"
    SAVE_AS_BTN_CQY = "//div[@class='dijitTabPaneWrapper dijitTabContainerTop-container dijitAlignCenter']//span[@title='Save as']"
    # SAVE AS DIALOG
    FILES_HOME_EXPAND_ICON_UNDER_SAVE_AS_DIALOG = "//div[@id='saveAsDialog']//span[text()='Files (Home)']/../../span[1]"
    SAVE_BUTTON_SAVE_AS_DIALOG = "//div[@id='saveAsDialog']//span[@id='saveAsOkButton_label']"
    FILE_NAME_SAVE_AS_DIALOG = "//div[@id='saveAsDialog']//input[@id='saveAsFileName']"
    RESULT_CONTAINER1 = "//div[@id = 'CodeViewHolder2output' and @widgetid = 'CodeViewHolder2output']"
    TAB_CODE = "//span[contains(text(),'CODE') and @class='tabLabel']"
    ENTRY_VAR = "//span[@class='keyword' and text()='var']"

    TEXT_SASSTUDIO_VERSION = "//*[@id='aboutDialogTable']/strong[1]"
    TEXT_SIGNOUT_MESSAGE = "//div[@class='infobox']/h3"
    TEXT_LOGON_PAGE_TITLE = "//head/title"
    TEXT_SASSTUDIO_DATE_TEXT =  "//*[@id='aboutDialogTable']/p/strong[1]"
    TEXT_SASSTUDIO_TABLE = "//*[@id='aboutDialogTable']/p"
    CLICK_ON_HELP_BUTTON="//span[@id='helpDDBdiv']"
    CLICK_ON_BACKGROUND_SUBMIT="//*[@id='dijit_MenuItem_33']"
    ABOUT_SASSTUDIO_INFO_DIALOG = "//*[@id='aboutDialogTable']"
    CLICK_ON_ABOUT_SAS_CLOSE = "//*[@id='aboutDialog_aboutCloseBtn_label']"
    CLICK_ON_ABOUT_SAS_MENU_ITEM ="//*[@id='aboutWebdms_text']"
    # Pane Titles
    SERVER_FILES_AND_FOLDERS = 'Server Files and Folders'
    TASK_AND_UTILITIES = 'Tasks and Utilities'
    SNIPPETS = 'Snippets'
    LIBRARIES = 'Libraries'
    FILE_SHORTCUTS = 'File Shortcuts'
    GIT_REPOSITORIES = 'Git Repository'
    # Elements under CQY File
    COLUMNS_TAB = "//span[@role='tab' and text()='COLUMNS']"
    FILTER_TAB = "//span[@role='tab' and text()='FILTER']"
    SOURCE_COLUMN_ROW_1 = "//table[contains(@id,'FilterTable')]/tr[1]/td[3]//label"
    SOURCE_COLUMN_ROW_2 = "//table[contains(@id,'FilterTable')]/tr[2]/td[3]//label"
    OPERATOR_ROW_1 = "//table[contains(@id,'FilterTable')]/tr[1]/td[4]//span"
    VALUES_ROW_1 = "//table[contains(@id,'FilterTable')]/tr[1]/td[5]//input"
    PLUS_BTN_FILTER_TAB = "//span[@class='dijitReset dijitInline dijitIcon sasAddIcon']"
    SASHELP_CLASS_EXPAND_ICON = "//div[@class='dijitDialogPaneContent']//div[@role='tree']/div/div/span[@data-dojo-attach-point='expandoNode']"
    SELECT_COLUMN_POPUP_AGE = "//div[@class='dijitDialogPaneContent']//span[text()='Age']"
    SELECT_COLUMN_POPUP_OK_BTN = "//span[text()='Select Column']/../../div[2]//span[text()='OK']"
    FIND_VALUE_BTN_ROW_2 = "//table[contains(@id,'FilterTable')]/tr[2]/td[6]//span[@title='Find Values']"
    SELECT_VALUE_POPUP_VALUE_TEXTBOX = "//input[@id='com_sas_webdms_views_components_SingleValueDialog_0_valueTextBox']"
    SELECT_VALUE_POPUP_OK_BTN = "//span[@id='com_sas_webdms_views_components_SingleValueDialog_0_okButton_label']"
    CQY_QUERY_RESULT_TABLE_ROWS = "//article[@aria-label='Query Results']//table//tbody/tr"
    POPUP_DONT_SAVE_BTN = "//span[contains(text(),\"Don't Save\")]"

    # Elements under import data tool ctl file
    IMPORT_TOOL_WORKSHEET_NAME_TEXTBOX = "//input[contains(@id,'WorksheetTextBox')]"
    OUTPUT_DATA_TAB = "//span[text()='OUTPUT DATA']"
    TOTAL_ROWS_COUNT_FOOTER = "//label[@id='totalRowsFooter']"
    TOTAL_COLUMN_COUNT_FOOTER = "//label[@id='columnsFooter']"
    REPLACE_BTN = "//div[@id='decisionDialog']//span[text()='Replace']"

    # Elements under Server Files and Folders
    NEW_DROPDOWN_SERVER_FILES_AND_FOLDERS = "//span[text()='New']/.."
    FOLDER_SHORTCUT_OPTION = "//td[text()='Folder Shortcut']"
    RMC_CREAT_OPTION = "//table[contains(@class, 'dijitMenuActive')]//td[text()='Create']"
    RMC_FILE_SHORTCUT_OPTION = "//table[contains(@class, 'dijitMenuActive')]//td[text()='File Shortcut']"
    RMC_LIBRARY_OPTION = "//table[contains(@class, 'dijitMenuActive')]//td[text()='Library']"

    def __init__(self, page):
        self.page = page
        self.action = Actions(page)

    @allure.step("sign out")
    def sign_out(self):
        Log.loggen(self.__class__.__name__).info("click sign out")
        self.action.click(self.SIGNOUT)

    @allure.step("click confirmation dialogue box yes button")
    def confirm_dialogue_yes_button(self):
        Log.loggen(self.__class__.__name__).info("click confirmation dialogue box yes button")
        self.action.click(self.SIGNOUT_CONFIRM_YES)

    @allure.step("verify confirmation dialogue")
    def is_confirmation_dialogue_visible(self):
        Log.loggen(self.__class__.__name__).info("verify confirmation dialogue")
        return self.action.is_visible(self.SIGNOUT_CONFIRM_DIALOGUE)

    @allure.step("select given pane")
    def select_pane(self, pane_title):
        Log.loggen(self.__class__.__name__).info("expand given pane")
        self.action.click("//span[text()='" + pane_title + "']")

    @allure.step("expand Files (Home) Section")
    def expand_files_section(self):
        Log.loggen(self.__class__.__name__).info("expand Files (Home) Section")
        self.action.click(self.FILES_HOME_EXPAND_ICON)

    @allure.step("get sign out message")
    def get_sign_out_message(self):
        Log.loggen(self.__class__.__name__).info("get sign out message")
        return self.action.get_text(self.TEXT_SIGNOUT_MESSAGE)
    
    @allure.step("get logon manager title")
    def get_logon_manager_title(self):
        Log.loggen(self.__class__.__name__).info("get logon manager title")
        return self.action.get_text(self.TEXT_LOGON_PAGE_TITLE)

    @allure.step("press back key")
    def press_back_key(self):
        Log.loggen(self.__class__.__name__).info("press back key")
        self.action.back()

    @allure.step("create library for given folder")
    def create_library(self, baseline_folder_name, library_name):
        Log.loggen(self.__class__.__name__).info("create library for given folder")
        self.action.right_click("//span[text()='" + baseline_folder_name + "']")
        self.action.click(self.CREATE_OPTION)
        self.action.click(self.LIBRARY_OPTION)
        self.action.fill(self.LIB_REF_NAME, library_name)
        # Ok elements is not getting recognised on popup so hitting enter key to create library
        # self.action.click(self.CREATE_LIB_REF_OK_BTN)
        self.action.press_enter_key(self.LIB_REF_NAME)

    def is_library_created(self, library_name):
        Log.loggen(self.__class__.__name__).info("is given library created")
        return self.action.is_visible("//span[text()='" + library_name.upper() + "']")

    def expand_library(self, library_name):
        Log.loggen(self.__class__.__name__).info("expand library")
        if "dijitTreeExpandoClosed" in self.action.get_attribute("//span[text()='" + library_name + "']/../../span[1]",
                                                                 'class'):
            self.action.click("//span[text()='" + library_name + "']/../../span[1]")

    def open_table_under_expanded_lib(self, table_name=None):
        if not table_name:
            table_name = "BASELINE_CLASS"
        self.action.double_click("//span[text()='" + table_name.upper() + "']")

    def is_lib_table_open(self, library_name, table_name=None):
        if not table_name:
            table_name = "BASELINE_CLASS"
        return self.action.is_visible("//span[text()='" + library_name.upper() + "." + table_name.upper() + "']")
    
    def expand_my_library(self):
        Log.loggen(self.__class__.__name__).info("expand my library")
        if "dijitTreeExpandoClosed" in self.action.get_attribute(self.MY_LIBRARIES_EXPAND_ICON, 'class'):
            self.action.click(self.MY_LIBRARIES_EXPAND_ICON)
            self.page.wait_for_timeout(2000)

    def expand_folder_under_Files(self, folder_name):
        Log.loggen(self.__class__.__name__).info("expand given folder under Files (Home) Section")
        self.action.click("//span[text()='" + folder_name + "']/../../span[1]")

    def clear_all_previous_messages_in_status_bar(self):
        Log.loggen(self.__class__.__name__).info("clear all previous messages in status bar")
        self.action.click(self.MSG_BUTTON_STATUS_BAR)
        self.action.click(self.CLEAR_ALL_MSG_BUTTON)
        self.action.click(self.CLOSE_BUTTON_MSG_DIALOG_BOX)

    def execute_sas_program_file(self, sas_program_file_name_with_ext):
        Log.loggen(self.__class__.__name__).info("execute given sas program file " + sas_program_file_name_with_ext)
        self.action.double_click("//div[@id='projects.tree']//span[text()='" + sas_program_file_name_with_ext + "']")
        self.page.wait_for_timeout(2000)
        self.action.click(self.RUN_BUTTON_SAS_PROGRAM)

    def open_message_dialog_box(self):
        Log.loggen(self.__class__.__name__).info("open message dialog box from status bar")
        self.action.click(self.MSG_BUTTON_STATUS_BAR)

    def is_msg_generated_for_program_execution(self, sas_program_file_name_with_ext):
        Log.loggen(self.__class__.__name__).info(
            "is message generated for program executed earlier " + sas_program_file_name_with_ext)
        return self.action.is_visible(
            "//div[@id='messageDialog']//td[contains(text(),'" + sas_program_file_name_with_ext + "')]")

    @allure.step("double click on provided folder")
    def open_folder(self, folderName):
        Log.loggen(self.__class__.__name__).info("double click on provided folder")
        BTN_BASELINE = "//span[@aria-label='"+folderName+"']"
        self.action.double_click(BTN_BASELINE)

    @allure.step("double click on provided file")
    def double_click(self, fileName):
        Log.loggen(self.__class__.__name__).info("double click on provided file")
        BTN_FILENAME = "//span[@aria-label='"+fileName+"']"
        self.action.double_click(BTN_FILENAME) 

    def close_all_open_tabs(self):
        Log.loggen(self.__class__.__name__).info("close all open tabs")
        count = self.action.count_dropdown_options("//div[contains(@class, 'dijitTabInner') and contains(@class, 'dijitTabContent') and contains(@class, 'dijitClosable')]/span[@title='Close']")
        for i in range(count-1,-1,-1):
            self.action.click("//div[contains(@class, 'dijitTabInner') and contains(@class, 'dijitTabContent') and contains(@class, 'dijitClosable')]/span[@title='Close']",i)
            self.page.wait_for_timeout(1000)
            if( self.action.is_visible(self.POPUP_DONT_SAVE_BTN) ):
                Log.loggen(self.__class__.__name__).info("click on don't save button")
                self.action.click(self.POPUP_DONT_SAVE_BTN)
            self.page.wait_for_timeout(1000)


    @allure.step("change to 'Visual Programmer' perspective")
    def change_perspective_to_visual_Programmer(self):
        Log.loggen(self.__class__.__name__).info("change to 'Visual Programmer' perspective")
        
        if not self.action.is_visible(self.CURRENT_PERSPECTIVE_VP) :
            #Click on Perspective DropDown List
            self.action.click(self.BTN_PERSPECTIVE)
            #Click on 'Visual Programming' button
            self.action.click(self.BTN_BTN_PERSPECTIVE_VP)

    @allure.step("click on process flow baseline file")
    def click_PF_Baseline(self):
        Log.loggen(self.__class__.__name__).info("click on process flow baseline file")
        self.action.click(self.BTN_PF_BASELINE)
        self.action.click(self.BTN_RUN)
        self.page.wait_for_timeout(20000)

    @allure.step("get process flow node status")
    def get_PF_Node_status(self, textName):
        Log.loggen("get process flow node status")
        pf_objectXPath = "//*[*='" + textName +"']/following::*[name()='image'][position()=2]"
        pf_Objectstatus = self.action.get_attribute(pf_objectXPath, 'xlink:href')
        Log.loggen().info(pf_Objectstatus)
        return pf_Objectstatus
       
    @allure.step("click on 'Summary Stat' entry")
    def click_on_summary_stat(self ): 
        Log.loggen(self.__class__.__name__).info("click on 'Summary Stat' entry")
        self.action.click(self.TAB_RESULTS) 
        self.action.double_click(self.ENTRY_SUMMARYSTAT)
        
    @allure.step("perform process flow steps")
    def perform_process_flow_steps(self ): 
        Log.loggen(self.__class__.__name__).info("perform process flow steps")
        self.action.click(self.BREADCRUM_PF_BASELINE)
        self.action.double_click(self.NODE_SUBFLOW2)
        self.action.double_click(self.ENTRY_LISTDATA)

    @allure.step("verify that result container is open or not")
    def is_result_container_open(self):
        Log.loggen(self.__class__.__name__).info("verify that result container is open or not")
        return self.action.is_visible(self.RESULT_CONTAINER)
    
    @allure.step("execute the sas program")
    def execute_sas_program(self):
        Log.loggen(self.__class__.__name__).info("execute the sas program")
        self.page.wait_for_timeout(2000)
        self.action.click(self.BTN_RUN_CODE)
        self.page.wait_for_timeout(2000)
        self.action.click(self.TAB_RESULTS)
        self.action.is_visible(self.RESULT_CONTAINER1)
        self.action.click(self.TAB_CODE)  

    @allure.step("verify that modified sas program ran without issue")
    def modify_sas_program(self):
        Log.loggen(self.__class__.__name__).info("verify that modified sas program ran without issue")  
        self.page.wait_for_timeout(2000)
        self.action.click(self.CURRENT_ACTIVE_PROGRAM_TAB_CODE_CONTENT)
        self.page.wait_for_timeout(2000)
        get_text = self.action.get_text(self.CURRENT_ACTIVE_PROGRAM_TAB_CODE_CONTENT)  
        Log.loggen(self.__class__.__name__).info(get_text)  
        expected_string = "proc sort data=SASHELP.CLASS out=work.sortBaseline equals;"
        if expected_string in get_text:
            get_text = "proc sort data=SASHELP.CLASS out=work.sortBaseline equals; by Name; run; proc print data=work.sortBaseline; var Age Name Weight; run;"
        
        self.action.click(self.PROGRAM_BASELINE_CLOSE_BTN)
        self.page.wait_for_timeout(2000)
        self.action.keyboard_key("F4")
        self.page.wait_for_timeout(2000)  
        self.action.click(self.CURRENT_ACTIVE_PROGRAM_TAB_CODE_CONTENT)

        self.action.type("proc sort data=SASHELP.CLASS out=work.sortBaseline equals; by Name; run; proc print data=work.sortBaseline; var Age Name Weight; run;")
        self.action.click(self.BTN_RUN_CODE)
        self.page.wait_for_timeout(2000) 
        self.action.click(self.TAB_RESULTS)
        self.action.is_visible(self.RESULT_CONTAINER1)
        self.action.click(self.TAB_CODE)
    
    @allure.step("verify that modified sas program stored without issue")
    def save_sas_program(self,baseline_folder_name,sas_program_file_name_with_ext):
        Log.loggen(self.__class__.__name__).info("verify that modified sas program stored without issue")
        self.action.click(self.SAVE_PROGRAM_BUTTON_ACTIVE_TAB)
        self.page.wait_for_timeout(2000) 
        self.action.click(self.FILES_HOME_EXPAND_ICON_UNDER_SAVE_AS_DIALOG)
        xpathvalue = "//div[@id='saveAsDialog']//span[text()='"+baseline_folder_name+"']"
        self.action.click(xpathvalue)
        self.action.fill(self.FILE_NAME_SAVE_AS_DIALOG,sas_program_file_name_with_ext)
        self.action.click(self.SAVE_BUTTON_SAVE_AS_DIALOG)

    @allure.step("click on help menu")
    def click_on_help_menu(self):
        Log.loggen(self.__class__.__name__).info("click on help menu")
        self.action.click(self.CLICK_ON_HELP_BUTTON)
        self.action.click(self.CLICK_ON_ABOUT_SAS_MENU_ITEM)

    @allure.step("confirm SAS Studio dialog")
    def is_aboutsasstudio_dialogue_visible(self):
        Log.loggen(self.__class__.__name__).info("confirm SAS Studio dialog")
        return self.action.is_visible(self.ABOUT_SASSTUDIO_INFO_DIALOG)
    
    @allure.step("get Version text from dialog")
    def get_version_text(self):
        Log.loggen(self.__class__.__name__).info("get Version text from dialog")
        return self.action.get_text(self.TEXT_SASSTUDIO_VERSION)
    
    @allure.step("get All Text from dialog")
    def get_all_text(self):
        Log.loggen(self.__class__.__name__).info("get All Text from dialog")
        return self.action.get_text(self.TEXT_SASSTUDIO_TABLE)
   
    @allure.step("background submit sas program")
    def background_submit_sas_program_file(self, sas_program_file_name_with_ext):
        Log.loggen(self.__class__.__name__).info("execute given sas program file " + sas_program_file_name_with_ext)
        self.action.right_click("//div[@id='projects.tree']//span[text()='" + sas_program_file_name_with_ext + "']")
        self.action.click(self.CLICK_ON_BACKGROUND_SUBMIT)

    @allure.step("validate filter in cqy file")
    def validate_existing_filter(self):
        Log.loggen(self.__class__.__name__).info("validate filter in cqy file")
        self.action.click(self.COLUMNS_TAB)
        self.action.click(self.FILTER_TAB)
        SOURCE_COLUMN_ROW_1_VALUE = self.action.get_text(self.SOURCE_COLUMN_ROW_1)
        assert SOURCE_COLUMN_ROW_1_VALUE == "Sex"
        OPERATOR_ROW_1_VALUE = self.action.get_text(self.OPERATOR_ROW_1)
        assert OPERATOR_ROW_1_VALUE == "Equals"
        VALUES_ROW_1 = self.action.page.locator(self.VALUES_ROW_1).input_value()
        assert VALUES_ROW_1 == "F"

    @allure.step("run cqy file")
    def run_cqy_file(self):
        Log.loggen(self.__class__.__name__).info("run cqy file")
        self.action.click(self.BTN_RUN_CQY)
        self.page.wait_for_timeout(2000)

    @allure.step("add new filter in cqy file")
    def add_new_filter(self):
        Log.loggen(self.__class__.__name__).info("add new filter in cqy file")
        self.action.click(self.PLUS_BTN_FILTER_TAB, 2)
        self.action.click(self.SASHELP_CLASS_EXPAND_ICON)
        self.action.click(self.SELECT_COLUMN_POPUP_AGE)
        self.action.click(self.SELECT_COLUMN_POPUP_OK_BTN)
        # add value 12 here and run
        self.action.click(self.FIND_VALUE_BTN_ROW_2)
        self.action.fill(self.SELECT_VALUE_POPUP_VALUE_TEXTBOX, "12")
        self.action.click(self.SELECT_VALUE_POPUP_OK_BTN)

    @allure.step("validate results per new filter")
    def validate_results_per_new_filter(self):
        Log.loggen(self.__class__.__name__).info("validate results per new filter")
        CQY_QUERY_RESULT_TABLE_ROWS_COUNT = self.action.count_dropdown_options(self.CQY_QUERY_RESULT_TABLE_ROWS)
        if(CQY_QUERY_RESULT_TABLE_ROWS_COUNT == 0):
            self.run_cqy_file()
            self.page.wait_for_timeout(2000)
        CQY_QUERY_RESULT_TABLE_ROWS_COUNT = self.action.count_dropdown_options(self.CQY_QUERY_RESULT_TABLE_ROWS)
        assert CQY_QUERY_RESULT_TABLE_ROWS_COUNT == 2

    @allure.step("verify that modified sas program stored without issue")
    def save_as_cqy_file(self,baseline_folder_name,cqy_file_name_with_ext):
        Log.loggen(self.__class__.__name__).info("verify that modified sas program stored without issue")
        self.action.click(self.SAVE_AS_BTN_CQY)
        self.page.wait_for_timeout(2000)
        self.action.click(self.FILES_HOME_EXPAND_ICON_UNDER_SAVE_AS_DIALOG)
        self.action.click("//div[@id='saveAsDialog']//span[text()='"+baseline_folder_name+"']")
        self.action.fill(self.FILE_NAME_SAVE_AS_DIALOG,cqy_file_name_with_ext)
        self.action.click(self.SAVE_BUTTON_SAVE_AS_DIALOG)

    @allure.step("validate updated filter in cqy file")
    def validate_updated_cqy_filter(self):
        Log.loggen(self.__class__.__name__).info("validate updated filter in cqy file")
        self.action.click(self.COLUMNS_TAB)
        self.action.click(self.FILTER_TAB)
        SOURCE_COLUMN_ROW_2_VALUE = self.action.get_text(self.SOURCE_COLUMN_ROW_2)
        assert SOURCE_COLUMN_ROW_2_VALUE == "Age", "Expected Age column not found in updated filter tab"+ \
            " but found "+SOURCE_COLUMN_ROW_2_VALUE

    @allure.step("open given file with double click")
    def open_file(self, fileName):
        Log.loggen(self.__class__.__name__).info("open given file with double click")
        BTN_FILENAME = "//span[@aria-label='"+fileName+"']"
        self.action.double_click(BTN_FILENAME)
        self.page.wait_for_timeout(2000)

    @allure.step("enter worksheet name")
    def enter_worksheet_name(self, worksheet_name):
        Log.loggen(self.__class__.__name__).info("enter worksheet name")
        self.action.fill(self.IMPORT_TOOL_WORKSHEET_NAME_TEXTBOX, worksheet_name)

    @allure.step("run import data tool ctl file")
    def run_import_data_tool_ctl_file(self):
        Log.loggen(self.__class__.__name__).info("run import data tool ctl file")
        self.action.click(self.BTN_RUN_CQY)
        self.page.wait_for_timeout(1000)
        if self.action.is_visible(self.REPLACE_BTN):
            Log.loggen(self.__class__.__name__).info("click on replace button")
            self.action.click(self.REPLACE_BTN)
        self.page.wait_for_timeout(2000)

    @allure.step("validate rows and columns imported under output data tab")
    def validate_rows_columns_imported_under_output_data_tab(self,row_count, column_count):
        Log.loggen(self.__class__.__name__).info("validate rows and columns imported under output data tab")
        self.action.click(self.OUTPUT_DATA_TAB)
        total_rows_footer = self.action.get_text(self.TOTAL_ROWS_COUNT_FOOTER)
        assert total_rows_footer == "Total rows: "+str(row_count), "Expected "+row_count+" rows but found "+ str(total_rows_footer)
        total_columns_footer = self.action.get_text(self.TOTAL_COLUMN_COUNT_FOOTER)
        assert total_columns_foocter == "Total columns: "+str(column_count), "Expected "+column_count+" columns but found "+ str(total_columns_footer)

    @allure.step("select new dropdown server files and folders")
    def select_new_dropdwon_server_files_and_folders(self):
        Log.loggen(self.__class__.__name__).info("select new dropdown server files and folders")
        self.action.click(self.NEW_DROPDOWN_SERVER_FILES_AND_FOLDERS)

    @allure.step("select folder shortcut option")
    def select_folder_shortcut(self):
        Log.loggen(self.__class__.__name__).info("select folder shortcut option")
        self.action.click(self.FOLDER_SHORTCUT_OPTION)

    @allure.step("add details to folder shortcut and save")
    def add_details_to_folder_shortcut_save(self, folder_shortcut_name, folder_path):
        Log.loggen(self.__class__.__name__).info("add details to folder shortcut and save")
        self.action.fill("#connectionNameInput", folder_shortcut_name)
        self.action.fill("#directoryInput_sas", folder_path)
        self.action.click("#remoteConnectionSave_label")
        self.page.wait_for_timeout(2000)

    @allure.step("verify folder shortcut is created")
    def is_folder_shortcut_created(self, folder_shortcut_name):
        Log.loggen(self.__class__.__name__).info("verify folder shortcut is created")
        self.action.click(self.FOLDER_SHORTCUT_EXPAND_ICON)
        self.page.wait_for_timeout(1000)
        return self.action.is_visible("//span[text()='" + folder_shortcut_name + "']")

    @allure.step("expand folder shortcut")
    def expand_folder_shortcut(self, folder_shortcut_name):
        Log.loggen(self.__class__.__name__).info("expand folder shortcut")
        self.action.scroll_into_view("//span[text()='" + folder_shortcut_name + "']/../../span[@data-dojo-attach-point='expandoNode']")
        if "dijitTreeExpandoClosed" in self.action.get_attribute("//span[text()='" + folder_shortcut_name + "']/../../span[@data-dojo-attach-point='expandoNode']", 'class'):
            self.action.click("//span[text()='" + folder_shortcut_name + "']/../../span[@data-dojo-attach-point='expandoNode']")
            self.page.wait_for_timeout(1000)

    @allure.step("create file shortcut for given file")
    def create_file_shortcut(self, file_name, folder_shortcut_name, shortcut_name):
        Log.loggen(self.__class__.__name__).info("create file shortcut for given file")
        self.action.right_click("//span[text()='" + folder_shortcut_name + "']/../../..//span[text()='"+file_name+"']")
        self.action.click(self.RMC_CREAT_OPTION)
        self.action.click(self.RMC_FILE_SHORTCUT_OPTION)
        self.action.fill("#shortcutName", shortcut_name)
        self.action.press_enter_key("#shortcutName")
        self.page.wait_for_timeout(2000)  # Wait for the shortcut to be created

    @allure.step("verify file shortcut is created")
    def is_file_shortcut_created(self, file_shortcut_name):
        Log.loggen(self.__class__.__name__).info("verify file shortcut is created")
        return self.action.is_visible("//td[text()='" + file_shortcut_name + "']")

    @allure.step("create library from folder shortcut")
    def create_library_from_shortcut(self, folder_shortcut_name, library_name):
        Log.loggen(self.__class__.__name__).info("create library from folder shortcut")
        self.action.right_click("//span[text()='" + folder_shortcut_name + "']")
        self.action.click(self.RMC_CREAT_OPTION)
        self.action.click(self.RMC_LIBRARY_OPTION)
        self.action.fill(self.LIB_REF_NAME, library_name)
        self.action.press_enter_key(self.LIB_REF_NAME)
        self.page.wait_for_timeout(2000)