from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
import time


class ElementUIFormLocator:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    def locate_conclusion_year(self):
        """定位结题年度日期选择器"""
        try:
            # 方法1：通过for属性定位
            conclusion_year = self.driver.find_element(By.XPATH,
                                                       "//label[@for='conclusionYear']/following-sibling::div//input[@class='el-input__inner']")

            # 方法2：通过标签文本定位
            # conclusion_year = self.driver.find_element(By.XPATH, "//label[text()='结题年度：']/following-sibling::div//input[@class='el-input__inner']")

            # 方法3：通过日期选择器的特定类定位
            # conclusion_year = self.driver.find_element(By.XPATH, "//div[contains(@class, 'el-date-editor--year')]//input[@class='el-input__inner']")

            return conclusion_year
        except Exception as e:
            print(f"定位结题年度失败: {e}")
            return None

    def locate_project_type_select(self):
        """定位资助类别下拉选择器"""
        try:
            # 方法1：通过for属性定位下拉框的输入框
            project_type_input = self.driver.find_element(By.XPATH,
                                                          "//label[@for='projectType']/following-sibling::div//input[@class='el-input__inner']")

            # 方法2：通过标签文本定位
            # project_type_input = self.driver.find_element(By.XPATH, "//label[text()='资助类别：']/following-sibling::div//input[@class='el-input__inner']")

            # 方法3：通过placeholder定位
            # project_type_input = self.driver.find_element(By.XPATH, "//input[@placeholder='请选择' and @readonly='readonly']")

            # 定位整个下拉容器（用于点击触发下拉）
            project_type_container = self.driver.find_element(By.XPATH,
                                                              "//label[@for='projectType']/following-sibling::div//div[@class='el-select']")

            return project_type_input, project_type_container
        except Exception as e:
            print(f"定位资助类别失败: {e}")
            return None, None

    def locate_application_code(self):
        """定位申请代码输入框"""
        try:
            # 方法1：通过for属性定位
            code_input = self.driver.find_element(By.XPATH,
                                                  "//label[@for='code']/following-sibling::div//input[@class='el-input__inner']")

            # 方法2：通过标签文本定位
            # code_input = self.driver.find_element(By.XPATH, "//label[text()='申请代码：']/following-sibling::div//input[@class='el-input__inner']")

            # 定位整个输入框容器（如果需要点击触发级联选择）
            code_container = self.driver.find_element(By.XPATH,
                                                      "//label[@for='code']/following-sibling::div//div[@class='el-input']")

            return code_input, code_container
        except Exception as e:
            print(f"定位申请代码失败: {e}")
            return None, None

    def set_conclusion_year(self, year):
        """设置结题年度"""
        conclusion_year_input = self.locate_conclusion_year()
        if conclusion_year_input:
            try:
                # 点击输入框打开日期选择器
                conclusion_year_input.click()
                time.sleep(0.5)

                # 清空并输入年份
                conclusion_year_input.clear()
                conclusion_year_input.send_keys(year)

                # 点击其他地方关闭日期选择器
                self.driver.find_element(By.TAG_NAME, "body").click()
                print(f"已设置结题年度: {year}")
                return True
            except Exception as e:
                print(f"设置结题年度失败: {e}")
                return False

    def select_project_type(self, option_text):
        """选择资助类别"""
        project_type_input, project_type_container = self.locate_project_type_select()
        if project_type_input and project_type_container:
            try:
                # 点击下拉框容器打开选项列表
                project_type_container.click()
                time.sleep(0.5)

                # 等待下拉选项出现并选择
                option_xpath = f"//div[@class='el-select-dropdown__item']/span[text()='{option_text}']"
                option = self.wait.until(EC.element_to_be_clickable((By.XPATH, option_xpath)))
                option.click()

                print(f"已选择资助类别: {option_text}")
                return True
            except Exception as e:
                print(f"选择资助类别失败: {e}")
                # 备用方法：通过可见文本定位
                try:
                    option = self.driver.find_element(By.XPATH,
                                                      f"//li[contains(@class, 'el-select-dropdown__item') and text()='{option_text}']")
                    option.click()
                    print(f"已选择资助类别(备用方法): {option_text}")
                    return True
                except:
                    return False

    def set_application_code(self, code_value):
        """设置申请代码（如果是级联选择器，可能需要特殊处理）"""
        code_input, code_container = self.locate_application_code()
        if code_input and code_container:
            try:
                # 点击输入框容器（可能触发级联选择器）
                code_container.click()
                time.sleep(0.5)

                # 如果是级联选择器，这里需要根据实际的下拉选项结构来选择
                # 暂时先尝试直接输入
                code_input.clear()
                code_input.send_keys(code_value)

                print(f"已设置申请代码: {code_value}")
                return True
            except Exception as e:
                print(f"设置申请代码失败: {e}")
                return False

    def get_all_form_fields(self):
        """获取所有表单字段的当前值"""
        fields = {}

        # 获取结题年度
        conclusion_year = self.locate_conclusion_year()
        if conclusion_year:
            fields['结题年度'] = conclusion_year.get_attribute('value')

        # 获取批准年度
        try:
            approval_year = self.driver.find_element(By.XPATH,
                                                     "//label[text()='批准年度：']/following-sibling::div//input[@class='el-input__inner']")
            fields['批准年度'] = approval_year.get_attribute('value')
        except:
            fields['批准年度'] = None

        # 获取项目批准号
        try:
            project_number = self.driver.find_element(By.XPATH,
                                                      "//label[contains(text(), '项目批准号')]/following-sibling::div//input[@class='el-input__inner']")
            fields['项目批准号'] = project_number.get_attribute('value')
        except:
            fields['项目批准号'] = None

        # 获取资助类别
        project_type_input, _ = self.locate_project_type_select()
        if project_type_input:
            fields['资助类别'] = project_type_input.get_attribute('value')

        # 获取申请代码
        code_input, _ = self.locate_application_code()
        if code_input:
            fields['申请代码'] = code_input.get_attribute('value')

        return fields


# 专门针对Element UI组件的XPath策略
class ElementUIXPathStrategies:
    """Element UI组件的XPath定位策略"""

    @staticmethod
    def el_input_by_label_for(for_value):
        """通过label的for属性定位Element UI输入框"""
        return f"//label[@for='{for_value}']/following-sibling::div//input[@class='el-input__inner']"

    @staticmethod
    def el_input_by_label_text(label_text):
        """通过label文本定位Element UI输入框"""
        return f"//label[text()='{label_text}']/following-sibling::div//input[@class='el-input__inner']"

    @staticmethod
    def el_select_container_by_label_for(for_value):
        """通过label的for属性定位Element UI选择器容器"""
        return f"//label[@for='{for_value}']/following-sibling::div//div[@class='el-select']"

    @staticmethod
    def el_select_option_by_text(option_text):
        """定位Element UI下拉选项"""
        return f"//div[@class='el-select-dropdown__item']/span[text()='{option_text}']"

    @staticmethod
    def el_date_picker_by_class():
        """定位Element UI日期选择器"""
        return "//div[contains(@class, 'el-date-editor')]//input[@class='el-input__inner']"


# 使用示例
def main():
    # 初始化浏览器
    driver = webdriver.Chrome()

    try:
        # 打开目标页面
        driver.get("your_target_url_here")

        # 创建表单定位器实例
        form_locator = ElementUIFormLocator(driver)

        # 设置表单字段
        form_locator.set_conclusion_year("2024")
        time.sleep(1)

        form_locator.select_project_type("面上项目")  # 根据实际选项调整
        time.sleep(1)

        form_locator.set_application_code("A0101")  # 根据实际代码格式调整
        time.sleep(1)

        # 获取表单当前值
        current_values = form_locator.get_all_form_fields()
        print("当前表单值：", current_values)

        # 点击检索按钮
        search_button = driver.find_element(By.XPATH, "//button[contains(@class, 'SolidBtn')]//span[text()='检索']")
        search_button.click()

    except Exception as e:
        print(f"操作失败: {e}")
    finally:
        input("按回车键关闭浏览器...")
        driver.quit()


# 更完整的表单操作类
class CompleteFormHandler:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)
        self.form_locator = ElementUIFormLocator(driver)

    def fill_search_form(self, search_params):
        """填写完整的搜索表单"""
        success = True

        # 结题年度
        if search_params.get('conclusion_year'):
            success &= self.form_locator.set_conclusion_year(search_params['conclusion_year'])

        # 批准年度
        if search_params.get('approval_year'):
            try:
                approval_input = self.driver.find_element(By.XPATH,
                                                          "//label[text()='批准年度：']/following-sibling::div//input[@class='el-input__inner']")
                approval_input.clear()
                approval_input.send_keys(search_params['approval_year'])
            except Exception as e:
                print(f"设置批准年度失败: {e}")
                success = False

        # 项目批准号
        if search_params.get('project_number'):
            try:
                project_number_input = self.driver.find_element(By.XPATH,
                                                                "//label[contains(text(), '项目批准号')]/following-sibling::div//input[@class='el-input__inner']")
                project_number_input.clear()
                project_number_input.send_keys(search_params['project_number'])
            except Exception as e:
                print(f"设置项目批准号失败: {e}")
                success = False

        # 资助类别
        if search_params.get('project_type'):
            success &= self.form_locator.select_project_type(search_params['project_type'])

        # 申请代码
        if search_params.get('application_code'):
            success &= self.form_locator.set_application_code(search_params['application_code'])

        return success

    def clear_form(self):
        """清空表单"""
        try:
            clear_button = self.driver.find_element(By.XPATH,
                                                    "//button[contains(@class, 'HollowBtn')]//span[text()='清空']")
            clear_button.click()
            return True
        except Exception as e:
            print(f"清空表单失败: {e}")
            return False

    def submit_search(self):
        """提交搜索"""
        try:
            search_button = self.driver.find_element(By.XPATH,
                                                     "//button[contains(@class, 'SolidBtn')]//span[text()='检索']")
            search_button.click()
            return True
        except Exception as e:
            print(f"提交搜索失败: {e}")
            return False


if __name__ == "__main__":
    main()