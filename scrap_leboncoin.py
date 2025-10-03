from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium_stealth import stealth
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import random
import pandas as pd

# Configuration des options pour plus de stealth
options = webdriver.ChromeOptions()
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")  # User-agent réaliste
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-extensions")
options.add_argument("--window-size=1920,1080")  # Taille d'écran standard
# Optionnel : Mode headless pour exécution invisible (décommentez pour la prod)
# options.add_argument("--headless")

# Service pour ChromeDriver (ajustez le chemin vers chromedriver.exe)
service = Service()  # Placez chromedriver.exe dans le dossier du script, ou ajustez le chemin

driver = webdriver.Chrome(service=service, options=options)

# Appliquer le stealth pour masquer l'automatisation
stealth(driver,
        languages=["fr-FR", "fr"],  # Français pour Leboncoin
        vendor="Google Inc.",
        platform="Win32",
        webgl_vendor="Intel Inc.",
        renderer="Intel Iris OpenGL Engine",
        fix_hairline=True,
)

wait = WebDriverWait(driver, 10)  # Attente explicite de 10 secondes max

try:
    # Navigation vers la page de recherche (ex. : annonces dans région 26)
    # Ajustez l'URL : category=2 pour voitures, =10 pour immobilier, etc. Retirez si pas de catégorie spécifique.
    driver.get("https://www.leboncoin.fr/locations=r_26")
    
    # Délai humain initial pour simuler un chargement naturel
    time.sleep(random.uniform(3, 5))
    
    # Optionnel : Affiner la recherche avec un mot-clé (décommentez et modifiez si besoin)
    # search_box = wait.until(EC.presence_of_element_located((By.NAME, "q")))
    # search_box.clear()
    # search_box.send_keys("voiture")  # Remplacez par votre terme de recherche (ex. : "appartement")
    # time.sleep(random.uniform(1, 2))
    # search_box.submit()
    # time.sleep(random.uniform(3, 5))  # Attendre la redirection
    
    # Attendre le chargement des annonces (sélecteur robuste pour les conteneurs)
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "[data-qa-id='aditem_container']")))
    
    # Scroll pour charger plus d'annonces dynamiquement (simule un utilisateur qui descend la page)
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight / 2);")
    time.sleep(random.uniform(2, 4))
    
    # Optionnel : Scroll supplémentaire pour plus de contenu
    # driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    # time.sleep(random.uniform(3, 5))
    
    # Récupérer les éléments des annonces
    templist = []
    ad_cards = driver.find_elements(By.CSS_SELECTOR, "[data-qa-id='aditem_container']")  # Tous les conteneurs d'annonces
    
    print(f"Nombre d'annonces trouvées : {len(ad_cards)}")
    
    for card in ad_cards[:10]:  # Limite à 10 pour test ; retirez [:10] pour scraper tout
        try:
            # Titre (dans le lien principal de l'annonce)
            title_element = card.find_element(By.CSS_SELECTOR, "a[data-qa-id='aditem_title']")
            title = title_element.text.strip()
            
            # Prix (dans le span dédié)
            price_element = card.find_element(By.CSS_SELECTOR, "[data-qa-id='aditem_price']")
            price = price_element.text.strip()
            
            # Ville/localisation (dans le span de localisation)
            city_element = card.find_element(By.CSS_SELECTOR, "[data-qa-id='aditem_location'] span")
            city = city_element.text.strip()
            
            # Ajouter à la liste des données
            templist.append({
                'Titre': title,
                'Price': price,
                'City': city
            })
            
            print(f"Scrapé : {title[:50]}... - {price} - {city}")  # Log tronqué pour le titre long
            
            # Pause aléatoire entre extractions pour simuler un humain
            time.sleep(random.uniform(0.5, 1.5))
            
        except NoSuchElementException as e:
            print(f"Élément manquant pour une annonce : {e}. On passe à la suivante.")
            continue
        except Exception as e:
            print(f"Erreur inattendue lors du scraping d'une annonce : {e}")
            continue
    
    # Créer le DataFrame une seule fois à la fin
    if templist:
        data = pd.DataFrame(templist)
        data.to_csv('table-leboncoin.csv', index=False, encoding='utf-8')
        print(f"Données exportées avec succès : {len(data)} annonces dans 'table-leboncoin.csv'")
        print(data.head())  # Afficher un aperçu des données
    else:
        print("Aucune donnée scrapée. Vérifiez les sélecteurs ou la page.")

except TimeoutException:
    print("Timeout : La page n'a pas chargé correctement. Vérifiez votre connexion ou les sélecteurs.")
except Exception as e:
    print(f"Erreur générale : {e}")
    # Optionnel : Prendre une capture d'écran pour debug
    driver.save_screenshot('debug_screenshot.png')
    print("Capture d'écran sauvegardée : debug_screenshot.png")

finally:
    # Toujours fermer le driver proprement
    driver.quit()
    print("Session terminée.")





# from selenium import webdriver
# from selenium_stealth import stealth
# from selenium.webdriver.common.by import By
# import pandas as pd

# options = webdriver.ChromeOptions()
# options.add_argument("--disable-blink-features=AutomationControlled")
# driver = webdriver.Chrome(options=options)
# stealth(driver,
#         languages=["en-US", "en"],
#         vendor="Google Inc.",
#         platform="Win32",
#         webgl_vendor="Intel Inc.",
#         renderer="Intel Iris OpenGL Engine",
#         fix_hairline=True,
#         )

# driver = webdriver.Chrome()
# driver.implicitly_wait(2)
# driver.get('https://www.leboncoin.fr/recherche?locations=r_26')

# html = driver.title

# driver.implicitly_wait(2)
# r = 1
# templist = []

# div = driver.find_elements(By.CLASS_NAME, 'styles_adCard__JzKik')
# driver.implicitly_wait(2)

# for elements in div:
#     title = elements.find_element(By.ID, 'adcard-title').text
#     driver.implicitly_wait(2)
#     price = elements.find_element(By.ID, 'price').text
#     driver.implicitly_wait(2)
#     city = elements.find_element(By.CLASS_NAME, 'p.text-caption.text-neutral').text

#     df = {
#         'Titre' : title,
#         'Price' : price,
#         'city'  : city
#     }

#     templist.append(df)
#     data = pd.DataFrame(templist)

#     r += 1

# data.to_csv('table-leboncoin.csv') 
# driver.quit()

# import requests

# reponse = requests.get("https://www.leboncoin.fr/recherche?locations=r_26")

# Vérifie que la requete fonction (status code 200)
# if reponse.status_code == 200:
#     html_content = reponse.content
#     print(html_content)
# else:
#     print(reponse)

# from selenium import webdriver
# from selenium.webdriver.common.by import By
# import pandas as pd

# driver = webdriver.Chrome()

# driver.get('https://www.leboncoin.fr/recherche?locations=r_26')

# html = driver.title

# driver.implicitly_wait(2)
# r = 1
# templist = []

# div = driver.find_elements(By.CLASS_NAME, 'styles_adCard__JzKik')
# driver.implicitly_wait(2)

# for elements in div:
#     title = elements.find_element(By.ID, 'adcard-title').text
#     driver.implicitly_wait(2)
#     price = elements.find_element(By.ID, 'price').text
#     driver.implicitly_wait(2)
#     city = elements.find_element(By.CLASS_NAME, 'p.text-caption.text-neutral').text

#     df = {
#         'Titre' : title,
#         'Price' : price,
#         'city'  : city
#     }

#     templist.append(df)
#     data = pd.DataFrame(templist)

#     r += 1

# data.to_csv('table-leboncoin.csv') 

# # driver.close()
