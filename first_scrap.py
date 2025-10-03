from selenium import webdriver
from selenium.webdriver.common.by import By
import pandas as pd
# import csv

driver = webdriver.Chrome()

driver.get('https://distilleriechatel.com/collections/rhum')

html = driver.title

driver.implicitly_wait(2)
r = 1
templist = []

div = driver.find_elements(By.CLASS_NAME, 'adcard_8f3833cd8')
    
for elements in div:
    title = elements.find_element(By.CLASS_NAME, 'title').text
    h1 = elements.find_element(By.CLASS_NAME, 'category').text
    price = elements.find_element(By.CLASS_NAME, 'price').text

    df = {
        'Titre' : title,
        'Category' : h1,
        'Price' : price
    }

    templist.append(df)
    data = pd.DataFrame(templist)

    r += 1
    
data.to_csv('table.csv')

driver.close()







