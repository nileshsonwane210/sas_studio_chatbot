import time
from playui.util.loggerUtils import Log


class Actions:
    BUTTON_YEAR = "//*[contains(@style,'visibility: visible')]//button[contains(@id,'cal--Head-B2')]"
    BUTTON_MONTH = "//*[contains(@style,'visibility: visible')]//button[contains(@id,'cal--Head-B1')]"
    YEARS = "//*[contains(@style,'visibility: visible')]//div[contains(@id,'cal--YP')]/div/div"
    MONTHS = "//*[contains(@style,'visibility: visible')]//div[contains(@id,'cal--MP')]/div/div"
    DAYS = "//*[contains(@style,'visibility: visible')]//*[contains(@id,'-cal--Month0-days')]/div[not(@aria-disabled)]"
    PREV_ARROW = "//*[contains(@style,'visibility: visible')]//button[contains(@id,'-cal--Head-prev')]"
    NEXT_ARROW = "//*[contains(@style,'visibility: visible')]//button[contains(@id,'-cal--Head-next')]"
    BUTTON_OK = "//*[contains(@style,'visibility: visible')]//button[contains(@id,'OK')]"
    TEXTBOX_FILTER = "input[placeholder='Filter']"
    BUTTON_OK_SEASON = "//bdi[text()='OK']/parent::span/parent::span/parent::button"
    RADIOBUTTON_PARTITIONING_DETAILS = "//input[@type='radio'][@name='__group32']"

    def __init__(self, page):
        self.page = page

    def click(self, locator, index=None):
        """This method is use for click on button or link.
        Args:
            locator (str): mandatory
            index (int): optional        
        """
        if index is not None:
            self.page.locator(locator).nth(index).click()
        else:
            self.page.locator(locator).click()


    def save_element_screenshot(self,file_name):
        self.page.screenshot(path='./screenshots/'+file_name+'.png')

    def save_screenshot(self,file_name):
        self.page.screenshot(path='./screenshots/'+file_name+'.png',full_page=True)

    def get_title(self):
        return self.page.title()


    def fill(self, locator, text, index=None):
        """
        This method is use for fill the text in textbox.
        Args:
            locator (str): mandatory
            text (str): mandatory
            index (int): optional       
        """
        if index is not None:
            self.page.locator(locator).nth(index).press('Control+A')
            self.page.locator(locator).nth(index).press('Delete')
            self.page.locator(locator).nth(index).fill(text)
        else:
            self.page.locator(locator).press('Control+A')
            self.page.locator(locator).press('Delete')
            self.page.locator(locator).fill(text)
            

    def check_on_checkbox(self, locator, index=None):
        """
        This method is use for check on checkbox.
        Args:
           locator (str): mandatory
           index (int) : optional        
        """
        if index is not None:
            if not self.page.locator(locator).nth(index).is_checked():
                self.page.locator(locator).nth(index).check(force=True)
            else:
                Log.loggen().info("checkbox is already checked")
        else:
            if not self.page.locator(locator).is_checked():
                self.page.locator(locator).check(force=True)
            else:
                Log.loggen().info("checkbox is already checked")

    def uncheck_on_checkbox(self, locator, index=None):
        """This method is use for uncheck the checkbox.
        Args:
            locator (type str): mandatory
            index (type int): optional        
        """
        if index is not None:
            if self.page.locator(locator).nth(index).is_checked():
                self.page.locator(locator).nth(index).uncheck(force=True)
            else:
                Log.loggen().info("checkbox is already unchecked")
        else:
            if self.page.locator(locator).is_checked():
                self.page.locator(locator).uncheck()
            else:
                Log.loggen().info("checkbox is already unchecked")

    def check_on_radiobutton(self, locator, index=None):
        """This method is use for select the radio button.
        Args:
            locator (type str): mandatory
            index (type int): optional       
        """
        if index is not None:
            if not self.page.locator(locator).nth(index).is_checked():
                self.page.locator(locator).nth(index).check()
            else:
                Log.loggen().info("radio button is already checked")
        else:
            if not self.page.locator(locator).is_checked():
                self.page.locator(locator).check()
            else:
                Log.loggen().info("radio button is already checked")

    def uncheck_on_radiobutton(self, locator, index=None):
        """This method is use for deselect the radio button.
        Args:
            locator (type str): mandatory
            index (type int): optional       
        """
        if index is not None:
            if self.page.locator(locator).nth(index).is_checked():
                self.page.locator(locator).nth(index).uncheck(force=True)
            else:
                Log.loggen().info("radio button is already unchecked")
        else:
            if self.page.locator(locator).is_checked():
                self.page.locator(locator).uncheck()
            else:
                Log.loggen().info("radio button is already unchecked")

    def select_by_value(self, locator, value):
        """This method is use for select the dropdown option by value.
        Args:
            locator (type str): mandatory
            value (type str): mandatory
        Returns: str
        """
        return self.page.locator(locator).select_option(value)

    def select_by_index(self, locator, index):
        """This method is use for select dropdown options by index.
        Args:
            locator (type str): mandatory
            index (type int): mandatory
        Returns: str
        """
        return self.page.locator(locator).select_option(index=index)

    def select_by_name(self, locator, name):
        """This method is use for select dropdown options by name.
        Args:
            locator (type str): mandatory
            name (type str): mandatory

        Returns: str
        """
        return self.page.locator(locator).select_option(label=name)

    def count_dropdown_options(self, locators):
        """This method is use for count dropdown options. 
        Args:
            locators (type str): mandatory          

        Returns: int
        """
        return self.page.locator(locators).count()

    def get_text(self, locator, index=None):
        """This method is use to get text.
        Args:
            locator (type str): mandatory
            index (type int): optional

        Returns: str
        """
        if index is not None:
            return self.page.locator(locator).nth(index).inner_text()
        else:
            return self.page.locator(locator).inner_text()

    def element_size(self, locators):
        """This method is use for count element size.
        Args:
            locators (type str): mandatory
            
        Returns: int

        """
        
        return self.page.locator(locators).count()

    def scroll_into_view(self, locator, index=None):
        """This method is use for scrolling.
        Args:
            locator (type str): mandatory
            index (type int): optional        
        """
        if index is not None:
            self.page.locator(locator).nth(index).scroll_into_view_if_needed()
        else:
            self.page.locator(locator).scroll_into_view_if_needed()

    def get_attribute(self, locator, attribute_name, index=None):
        """This method is use to get attribute.
        Args:
            locator (type str): mandatory
            attribute name : mandatory
            index (type int): optional
        Returns: str
        """
        if index is not None:
            return self.page.locator(locator).nth(index).get_attribute(attribute_name)
        else:
            return self.page.locator(locator).get_attribute(attribute_name)

    def upload_file(self, locator, file_path, index=None):
        """This method is use for upload file and it will only work if input type is file.
        Args:
            locator (type str): mandatory
            file path (type str): mandatory
            index (type int): optional
        """
        if index is not None:
            self.page.locator(locator).nth(index).set_input_files(file_path)
        else:
            self.page.locator(locator).set_input_files(file_path)

    def frame(self, locator):
        f = self.page.frame_locator(locator)
        """This method is use for switch to iframe.
        Args:
            locator (type str): mandatory
            
        Returns: iframe object
        """
        return Actions(f)
        
    def hover(self, locator, index=None):
        """This method is use for hover the mouse.
        Args:
            locator (type str): mandatory
            index (type int): optional        
        """
        if index is not None:
            return self.page.locator(locator).nth(index).hover()
        else:
            return self.page.locator(locator).hover()

    def double_click(self, locator, index=None):
        """This method is use for double click.
        Args:
            locator (type str): mandatory
            index (type int): optional
        """
        if index is not None:
            self.page.locator(locator).nth(index).dblclick()
        else:
            self.page.locator(locator).dblclick()

    def right_click(self, locator, index=None):
        """This method is use for right click.
        Args:
            locator (type str): mandatory
            index (type int): optional
        """
        if index is not None:
            self.page.locator(locator).nth(index).click(button='right')
        else:
            self.page.locator(locator).click(button='right')

    def press_enter_key(self, locator, index=None):
        """This method is use to press enter key.
        Args:
            locator (type str): mandatory
            index (type int): optional
        """
        if index is not None:
            self.page.locator(locator).nth(index).press('Enter')
        else:
            self.page.locator(locator).press('Enter')

    def press_tab_key(self, locator, index=None):
        """This method is use to press tab key.
        Args:
            locator (type str): mandatory
            index (type int): optional
        """
        if index is not None:
            self.page.locator(locator).nth(index).press('Tab')
        else:
            self.page.locator(locator).press('Tab')

    def press_key(self, locator, key_name, index=None):
        """This method is use to press any key.
        Args:
            locator (type str): mandatory
            key name (type str) : mandatory
            index (type int) : optional
        """
        if index is not None:
            self.page.locator(locator).nth(index).press(key_name)
        else:
            self.page.locator(locator).press(key_name)

    def is_enabled(self, locator, index=None):
        """ This method is to check the element enable or not.
        Args:
            locator (type str): mandatory
            index (type int): optional
        Returns: boolean
        """
        if index is not None:
            return self.page.locator(locator).nth(index).is_enabled()
        else:
            return self.page.locator(locator).is_enabled()

    def is_checked(self, locator, index=None):
        """This method is to check the checkbox is checked or not.
        Args:
            locator (type str): mandatory
            index (type int): optional
        Returns: boolean
        """
        if index is not None:
            return self.page.locator(locator).nth(index).is_checked()
        else:
            return self.page.locator(locator).is_checked()

    def is_hidden(self, locator, index=None):
        """This method is to check the element is hidden or not.
        Args:
            locator (type str): mandatory
            index (type int): optional
        Returns: boolean
        """
        if index is not None:
            return self.page.locator(locator).nth(index).is_hidden()
        else:
            return self.page.locator(locator).is_hidden()

    def is_visible(self, locator, index=None):
        """This method is to check the element is visible or not.
        Args:
            locator (type str): mandatory
            index (type int): optional
        Returns: boolean
        """
        if index is not None:
            return self.page.locator(locator).nth(index).is_visible()
        else:
            return self.page.locator(locator).is_visible()        
    
    def is_disabled(self, locator, index=None):
        """This method is to check the element disable or not.
        Args:
            locator (type str): mandatory
            index (type int): optional
        Returns: boolean
        """
        if index is not None:
            return self.page.locator(locator).nth(index).is_disabled()
        else:
            return self.page.locator(locator).is_disabled()
    
    def drag_and_drop(self, source_locator, target_locator):
        """This method is use for drag and drop.
        Args:
            source_locator (type str): mandatory
            target_locator (type str): mandatory
        """
        self.page.drag_and_drop(source_locator, target_locator)

    def back(self):
        """This method is use for navigate to the previous page in history.
        """
        self.page.go_back()

    def forward(self):
        """This method is use for navigate to the next page in history.
        """
        self.page.go_forward()

    def keyboard_key(self, key_name):
        """This method is use for enter key from keyboard.
        Args:
            key_name (type str): mandatory
        """
        self.page.keyboard.press(key_name)

    def type(self, text):
        """This method is use for type text from keyboard.
        Args:
            text (type str): mandatory
        """
        self.page.keyboard.type(text)

    def scroll(self, horizontal, vertical):
        """This method is use for mouse scroll.
        Args:
            horizontal (type float): mandatory
            vertical (type float): mandatory
        """
        self.page.mouse.wheel(horizontal, vertical)
        
    def reload_page(self):
        """this method is use for reload the web page
        """
        self.page.reload()
    
    # products = "ALL DEPARTMENTS->HOME->FASHION->HOME DECOR->FRAMES"
    def select_product(self, products):
        products_hierarchy = products.split("->")
        a = 0
        for product in products_hierarchy:
            a = a + 1
            index_locator = "//*[text()='{}']/parent::div/parent::div/parent::div/parent::td/parent::tr".format(product)
            if not a == len(products_hierarchy):
                locator = "//*[text()='{}']/parent::div/parent::div/parent::div/span".format(product)
                self.press_key(locator, "ArrowDown")
                time.sleep(1)
                self.click(locator)
            if a == len(products_hierarchy) - 1:
                c = int(self.get_attribute(index_locator, "data-sap-ui-rowindex"))
            elif a == len(products_hierarchy):
                b = int(self.get_attribute(index_locator, "data-sap-ui-rowindex"))
        self.check_on_checkbox(
            "//div[contains(@id,'sapUiTableRowHdrScr')]/div[@aria-level='" + str(a) + "']/span[@role='checkbox']",
            (b - c - 1))

    # date format dd/mm/yyyy
    def select_date(self, str_date, locator):
        """This method is use to select date from calender.
        date format : dd/mm/yyyy
        Args:
            str_date (type str): mandatory
            locator (type str): mandatory
        """
        date = int(str_date.split("/")[0])
        month = int(str_date.split("/")[1])
        year = int(str_date.split("/")[2])
        self.click(locator)
        self.click(self.BUTTON_YEAR)

        is_year = True
        while is_year:
            count = self.element_size(self.YEARS)
            min_year = self.get_text(self.YEARS, 0)
            if (year >= int(min_year)) and (year <= (int(min_year) + count - 1)):
                i = year - int(min_year)
                Log.loggen().info("years : ", self.get_text(self.YEARS, i))
                self.click(self.YEARS, i)
                is_year = False
            elif year < int(min_year):
                self.click(self.PREV_ARROW)
            else:
                self.click(self.NEXT_ARROW)
        self.click(self.BUTTON_MONTH)
        self.click(self.MONTHS, month - 1)
        self.click(self.DAYS, date - 1)
        self.click(self.BUTTON_OK)

    def get_project_detail(self, project_name, *column_names):        
        row = (self.get_attribute("//*[text()='{}']".format(project_name), "id")[-1])
        Log.loggen(self.__class__.__name__).info("row: ", row)
        id_attribute = self.get_attribute("//*[text()='{}']/parent::div/parent::td".format(project_name), "id")
        Log.loggen(self.__class__.__name__).info("id_attribute: ", id_attribute)
        table = (id_attribute[len('__table')])
        Log.loggen(self.__class__.__name__).info("table : ", table)
        project_detail = []
        for column_name in column_names:
            column = self.get_attribute("//*[text()='{}']/parent::label/parent::div/parent::div".format(column_name),
                                        "data-sap-ui-colindex")
            project_detail.append(self.get_text("#__table{}-rows-row{}-col{}".format(table, row, column)))
        Log.loggen(self.__class__.__name__).info(project_detail)
        Log.loggen(self.__class__.__name__).info("project details: ", project_detail)
        return project_detail

    def open_project_and_get_column_text(self, project_name, column_name):
        self.click("//*[text()='{}']".format(project_name))
        Log.loggen(self.__class__.__name__).info("locator: ", "//*[text()='{}']".format(project_name))
        column = self.get_attribute("//*[text()='" + column_name + "']/parent::label/parent::div/parent::div",
                                    "data-sap-ui-colindex")
        Log.loggen(self.__class__.__name__).info("column: ", column)
        locator = "//*[contains(@id,'col" + column + "-row')]"
        size = self.element_size(locator)
        i = 0
        column_list = []
        while size > i:
            Log.loggen(self.__class__.__name__).info(self.get_text(locator, i))
            text = self.get_text(locator, i)
            if len(text) > 0:
                column_list.append(text)
            self.press_key(locator, "ArrowDown", i)
            time.sleep(1)
            i = i + 1
            if i == size - 1:
                while len(self.get_text(locator, i)) > 0:
                    column_list.append(self.get_text(locator, i))
                    i = 0
                    while size - 1 > i:
                        Log.loggen(self.__class__.__name__).info("inside while ", i, self.get_text(locator, i))
                        text = self.get_text(locator, i)
                        if text not in column_list and len(text) > 0:
                            column_list.append(text)
                        self.press_key(locator, "ArrowDown", i)
                        time.sleep(1)
                        i = i + 1

        Log.loggen(self.__class__.__name__).info(column_list)
        return column_list

    def select_specific_row(self, row_name):
        self.fill(self.TEXTBOX_FILTER, row_name)
        row_locator = "//*[text()='" + row_name + "']/parent::div/parent::td/parent::tr"
        self.click(row_locator)
        self.click(self.BUTTON_OK_SEASON, 2)

    def select_partition_details(self, partition_type, *attribute_names):
        if partition_type == "By product attribute":
            self.check_on_radiobutton('div[role="radio"]:has-text("' + partition_type + '")')
            for attribute_name in attribute_names:
                attribute_locator = "//span[text()='" + attribute_name + "']/parent::div/parent::td/parent::tr"
                id = self.get_attribute(attribute_locator, 'id')
                row = id[-1]
                table = id.split('-')[0]
                checkbox_locator = "//div[(@id='{}-rows-selectionControl-row{}')]".format(table, row)
                self.check_on_checkbox(checkbox_locator)
            self.click(self.BUTTON_OK)
        else:
            partition_type = "By product level"
            self.check_on_radiobutton('div[role="radio"]:has-text("' + partition_type + '")')
            for attribute_name in attribute_names:
                self.select_specific_row(attribute_name)

    def get_all_rows_text_from_table(self, row_locator):
        rows = self.page.locator(row_locator).locator(":scope").all_inner_texts()
        Log.loggen(self.__class__.__name__).info("num of row", rows)
        text_list = []
        num_of_row = 0
        for i in rows:
            if i:
                print(i)
                text_list.append(i)
                num_of_row = num_of_row + 1

        print("size: ", num_of_row)
        print("text_list: ", text_list)
        return text_list

    def select_row(self, entity_name):
        self.click("//*[text()='{}']/parent::div/parent::td/parent::tr".format(entity_name))

    def get_text_from_column(self, column_locators):
        text_list = []
        time.sleep(1)
        text = self.get_text(column_locators, 1)
        size = self.element_size(column_locators)
        for i in range(size):
            text = self.get_text(column_locators, i)
            if text:
                text = self.get_text(column_locators, i)
                text_list.append(text)                   

        Log.loggen(self.__class__.__name__).info(text_list)
        print(text_list)        
        return text_list        
    
    def select_from_dropdown_arrow_down(self,locator,rule_type):
        
        if self.get_text(locator) == rule_type:
            self.click(locator)
        else:
            self.press_key(locator, "ArrowDown")
            locator = locator
            self.select_from_dropdown_arrow_down(locator,rule_type)


    def select_prod_or_geo_1(self,products_hierarchy,tree_hier,expansion_locator):
        if type(products_hierarchy) == str:
            products_hierarchy = products_hierarchy.split("->")
        time.sleep(2)
        index = 0
        for product in products_hierarchy:
            element_count = self.element_size(tree_hier)
            if element_count > 0:
                elements = self.page.locator(tree_hier)
                while index <= element_count:
                    print(self.get_text(tree_hier,index))
                    if self.get_text(tree_hier,index) == product:
                        self.click(expansion_locator,index)
                        if len(products_hierarchy) == 1:
                            self.click(tree_hier,index)
                            
                            
                        products_hierarchy.pop(0)
                        print(len(products_hierarchy))
                        if len(products_hierarchy) > 0:
                            return self.select_prod_or_geo(products_hierarchy,tree_hier,expansion_locator)
                        else:
                            print("node selected successfully")
                            break
                        
                    else:
                        index +=1
                        continue

    def select_prod_or_geo(self,products_hierarchy):
        if type(products_hierarchy) == str:
            products_hierarchy = products_hierarchy.split("->")
        time.sleep(2)
        no_of_hirarchy = len(products_hierarchy)
        counter = 1
        for product in products_hierarchy:
            if counter == no_of_hirarchy:
               self.click("//label[text()='"+product+"']/preceding::span[2]")
               break
            else:
                self.click("//label[text()='"+product+"']/preceding::span[1]")
            counter = counter+1
                    
    def wait_until_element_is_visible(self, locator, timeout, index=None):
        """This method is use to wait for a web element to visible.
        Args:
            locator (type str): mandatory
            timeout (type sec): mandatory
            index (type int): optional
        """
        is_element_visible = False
        i = 0
        while(not is_element_visible and i<timeout):
            if index is not None:
                is_element_visible = self.is_visible(locator, index) 
            else:
                is_element_visible = self.is_visible(locator) 
            time.sleep(1)
            i =i+1 
        return is_element_visible
    
    def click_at_specific_position(self, locator, x_coordinate, y_coordinate, click_type=None, modifiers_type=None):
        """this method is use to click any specific co-ordinate position on canvas
        Args: 
            locator (type str) :  mandatory   
            x_coordinate (type int): mandatory
            y_coordinate (type int): mandatory      
            click_type (type str): optional, "left"|"right"|"middle", Defaults to left.
            modifiers_type (type str): optional, "Alt"|"Control"|"Meta"|"Shift"            
        """
        if click_type is not None and modifiers_type is not None:
            self.page.locator(locator).click(button=click_type, modifiers=[modifiers_type], position={"x": x_coordinate, "y": y_coordinate})
        elif click_type is not None:
            self.page.locator(locator).click(button=click_type, position={"x": x_coordinate, "y": y_coordinate})
        elif modifiers_type is not None:
            self.page.locator(locator).click(modifiers = [modifiers_type], position={"x":x_coordinate, "y": y_coordinate})
        else:    
            self.page.locator(locator).click(position={"x":x_coordinate, "y": y_coordinate})
            
    def create_process_template(self, template_name, component, sub_component):
        """this method is use to create process template
        Args:
            template_name (type str): mandatory
            component (type str): mandatory
            sub_component (type str): mandatory
        """
        self.fill("//*[@value='New Template']", template_name)
        self.click("//div[text()='Flow Definition']/parent::div")
        component_locator = "//span[text()='{}']/parent::label/parent::span/parent::div/parent::div".format(component)

        sub_component_locator = "//*[text()='{}']/parent::div/parent::div/parent::li".format(sub_component)
        self.click(component_locator)
        self.drag_and_drop(sub_component_locator, "//*[@aria-label='Process Flow']")      
        width = int(self.get_attribute("canvas", "width"))
        height = int(self.get_attribute("canvas", "height"))
        self.click_at_specific_position("canvas", x_coordinate=width/2, y_coordinate=height/2) 


    def select_multiple_values_table(self,locator,list1):
        '''
        This is used for selection of checkboxes from web table using column values
        '''

        time.sleep(10)
        size = self.element_size(locator)
        print(size)

        for i in range(size):
            name = self.get_text(locator, i)
            print(name)

            if name in list1:
                print(name)
                list1.remove(name)
                self.click(locator+"//ancestor-or-self::div[@class='sas_components-Table-Table_body-container']/div/div/div[1]",i)


    
    def validate_input_value(self,locator,text):
        '''This will check value entered by user'''
        if self.get_attribute(locator,"value") == text:
            pass
        else:
            assert False

    def type_on_text_area_element(self,locator, text, index=None):
        """
        This method is use for writing the text in textbox.
        Args:
            locator (str): mandatory
            text (str): mandatory
            index (int): optional       
        """
        if index is not None:
            self.page.locator(locator).nth(index).type(text)
        else:
            self.page.locator(locator).type(text)