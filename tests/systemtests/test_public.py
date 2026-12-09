from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from tests.systemtests.base import BaseSeleniumTest, localHost
from app import db
from app.models import User

# extends the BaseSeleniumTest class, which sets up the testing var for selenium
class PublicSeleniumTests(BaseSeleniumTest):
    """Selenium tests for routes accessible without authentication."""

    def test_index(self):
        self.driver.get(localHost)  # Gets homepage url

    def test_faq(self):
        self.driver.get(localHost)  # Gets homepage url
        element = self.driver.find_element(By.ID, 'faq')
        self.driver.execute_script("arguments[0].scrollIntoView()", element)
        element.click()
        # check url is correct
        WebDriverWait(self.driver, timeout=10).until(
            EC.url_contains("/faq")
        )
        faqTitle = self.driver.find_element(By.TAG_NAME, "h1")
        assert faqTitle.text == "Frequently Asked Questions"

    def test_contact_us(self):
        self.driver.get(localHost)  # Gets homepage url
        element = self.driver.find_element(By.ID, 'contactus')  # Clicks Contact Us link
        self.driver.execute_script("arguments[0].scrollIntoView()", element)
        element.click()
        # check url is correct
        WebDriverWait(self.driver, timeout=10).until(
            EC.url_contains("/contactus")
        )
        contactTitle = self.driver.find_element(By.TAG_NAME, "h1")
        assert contactTitle.text == "Contact Us"

    def test_register(self):
        self.driver.get(localHost)  # Gets homepage url
        element = self.driver.find_element(By.ID, 'register')  # Clicks the register link
        self.driver.execute_script("arguments[0].scrollIntoView()", element)
        element.click()
        # check url is correct
        WebDriverWait(self.driver, timeout=10).until(
            EC.url_contains("/register")
        )
        # Register a new user
        self.driver.find_element(By.ID, 'email').send_keys("newuser@example.com")
        self.driver.find_element(By.ID, 'username').send_keys("newuser")
        self.driver.find_element(By.ID, 'password').send_keys("Newpassword1234!")
        self.driver.find_element(By.ID, 'repeat_password').send_keys("Newpassword1234!")
        element = self.driver.find_element(By.ID, 'log')
        self.driver.execute_script("arguments[0].click()", element)
        # Registration now requires email confirmation before login, so we land
        # back on /login rather than the dashboard.
        WebDriverWait(self.driver, timeout=10).until(
            EC.url_contains("/login")
        )
        # Confirm the account directly (the user would normally click the emailed link).
        user = User.query.filter_by(username="newuser").first()
        user.email_confirmed = True
        db.session.commit()
        # Now the new user can log in.
        self.driver.find_element(By.ID, 'username').send_keys("newuser")
        self.driver.find_element(By.ID, 'password').send_keys("Newpassword1234!")
        element = self.driver.find_element(By.ID, 'log')
        self.driver.execute_script("arguments[0].click()", element)
        # check url is dash
        WebDriverWait(self.driver, timeout=10).until(
            EC.url_contains("/dash")
        )
        # check that the greeting is correct
        greeting = self.driver.find_element(By.ID, 'title_username')
        self.assertEqual(greeting.text, 'Hello, newuser!')
        # Logout the new user
        self.driver.find_element(By.ID, 'logout').click()
        # check url is login
        WebDriverWait(self.driver, timeout=10).until(
            EC.url_contains("/login")
        )

    def test_loginlogout(self):
        self.driver.get(localHost + "login")  # Gets login url

        WebDriverWait(self.driver, timeout=10).until(
            EC.presence_of_element_located((By.ID, 'login'))
        )

        self.driver.find_element(By.ID, 'username').send_keys("gerald")
        self.driver.find_element(By.ID, 'password').send_keys("P@ssw01d")
        element = self.driver.find_element(By.ID, 'log')
        self.driver.execute_script("arguments[0].click()", element)

        WebDriverWait(self.driver, timeout=10).until(
            EC.presence_of_element_located((By.ID, 'title_username'))
        )

        greeting = self.driver.find_element(By.ID, 'title_username')
        self.assertEqual(greeting.text, 'Hello, gerald!')

        self.driver.find_element(By.ID, 'logout').click()

        WebDriverWait(self.driver, timeout=10).until(
            EC.presence_of_element_located((By.ID, 'login'))
        )
        msg = self.driver.find_element(By.ID, 'msg')
        self.assertEqual(msg.text, 'You have been logged out.')

    def test_register_fail(self):
        self.driver.get(localHost + "register")

        WebDriverWait(self.driver, timeout=10).until(
            EC.presence_of_element_located((By.ID, 'register'))
        )

        # Test Case: Fail to fill all fields required.
        # The unittests go into a lot more checking on different types of errors, but
        # Here, we're just making sure we've been redirected/stopped correctly.
        element = self.driver.find_element(By.ID, 'log')
        self.driver.execute_script("arguments[0].click()", element)

        WebDriverWait(self.driver, timeout=10).until(
            EC.presence_of_element_located((By.ID, 'error'))
        )
        error = self.driver.find_element(By.ID, 'error')
        self.assertEqual(error.text, 'All fields are required.')

    def test_login_incorrect(self):
        self.driver.get(localHost + "login")  # Gets login url

        WebDriverWait(self.driver, timeout=10).until(
            EC.presence_of_element_located((By.ID, 'login'))
        )

        self.driver.find_element(By.ID, 'username').send_keys("gerald")
        self.driver.find_element(By.ID, 'password').send_keys("bar")
        element = self.driver.find_element(By.ID, 'log')
        self.driver.execute_script("arguments[0].click()", element)

        WebDriverWait(self.driver, timeout=10).until(
            EC.presence_of_element_located((By.ID, 'login'))
        )

        WebDriverWait(self.driver, timeout=10).until(
            EC.presence_of_element_located((By.ID, 'msg'))
        )
        error = self.driver.find_element(By.ID, 'msg')
        self.assertEqual(error.text, 'Invalid username or password')

        self.driver.find_element(By.ID, 'username').send_keys("fakeuser")
        self.driver.find_element(By.ID, 'password').send_keys("bar")
        element = self.driver.find_element(By.ID, 'log')
        self.driver.execute_script("arguments[0].click()", element)

        WebDriverWait(self.driver, timeout=10).until(
            EC.presence_of_element_located((By.ID, 'login'))
        )

        error = self.driver.find_element(By.ID, 'msg')
        self.assertEqual(error.text, 'Invalid username or password')
