import subprocess
import sys

def instalar(paquete):
    subprocess.check_call([sys.executable, "-m", "pip", "install", paquete])

for libreria in ["selenium", "webdriver-manager"]:
    instalar(libreria)


import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# Tus datos :)

RFC = ""               
PASSWORD = ""   
ANIO = "2026"                
MES = "01"                    
DIA = ""              



# Donde vamos a guardar las facturas
CARPETA_DESCARGAS = os.path.join(os.path.expanduser("~"), "Downloads", "facturas_sat")




URL_LOGIN = "https://portalcfdi.facturaelectronica.sat.gob.mx/"


#Elementos HTML del portal
ID_RADIO_FECHA = "ctl00_MainContent_RdoFechas"
NAME_SELECT_ANIO = "ctl00$MainContent$CldFecha$DdlAnio"
NAME_SELECT_MES = "ctl00$MainContent$CldFecha$DdlMes"
NAME_SELECT_DIA = "ctl00$MainContent$CldFecha$DdlDia"
ID_BOTON_BUSCAR = "ctl00_MainContent_BtnBusqueda"
ID_RESULTADOS = "ctl00_MainContent_UpnlResultados"


def crear_driver():
    os.makedirs(CARPETA_DESCARGAS, exist_ok=True)

    opciones = Options()
    prefs = {
        "download.default_directory": CARPETA_DESCARGAS,
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True,
        "profile.default_content_setting_values.automatic_downloads": 1,
        "profile.default_content_settings.popups": 0,
    }
    opciones.add_experimental_option("prefs", prefs)
    opciones.add_argument("--start-maximized")
    opciones.add_argument("--disable-popup-blocking")

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=opciones
    )
    return driver


def login(driver):

    driver.get(URL_LOGIN)
    wait = WebDriverWait(driver, 30)

    try:
        campo_rfc = wait.until(EC.presence_of_element_located((By.ID, "rfc")))
        campo_rfc.clear()
        campo_rfc.send_keys(RFC)

        campo_pass = driver.find_element(By.ID, "password")
        campo_pass.clear()
        campo_pass.send_keys(PASSWORD)
        print("RFC y contraseña listos")
    except Exception:
        print("No se encontraron los campos de login automáticamente.")
        print("Llena el RFC y la contraseña tu solito :(")


    print("\n" + "=" * 55)
    print("  RESUELVE EL CAPTCHA Y HAZ CLIC EN ENVIAR")
    print("  Cuando ya estés DENTRO del portal, regresa aquí")
    print("  y presiona ENTER para continuar.")
    print("=" * 55)
    input("\n>>> Presiona ENTER cuando ya hayas iniciado sesión... ")


def ir_a_facturas_recibidas(driver):
    url_recibidas = "https://portalcfdi.facturaelectronica.sat.gob.mx/ConsultaReceptor.aspx"
    driver.get(url_recibidas)
    print("Navegando a Facturas Recibidas...")
    time.sleep(3)


def aplicar_filtro_fecha(driver):
    wait = WebDriverWait(driver, 30)

    radio = wait.until(EC.presence_of_element_located((By.ID, ID_RADIO_FECHA)))

#Esto es lo que hace que se recorra la tabla y podamos seleccionar una tras otra las facturas

    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", radio)
    time.sleep(1)
    driver.execute_script("arguments[0].click();", radio)
    print("Radio 'Fecha de Emisión' seleccionado.")
    time.sleep(3) 

    wait.until(EC.presence_of_element_located((By.NAME, NAME_SELECT_ANIO)))

    try:
        Select(driver.find_element(By.NAME, NAME_SELECT_ANIO)).select_by_visible_text(ANIO)
        print(f"Año {ANIO} seleccionado.")
    except Exception as e:
        print(f"No se pudo seleccionar el año por texto: {e}")
        print("Intentando por valor...")
        Select(driver.find_element(By.NAME, NAME_SELECT_ANIO)).select_by_value(ANIO)
    time.sleep(2)

    try:
        Select(driver.find_element(By.NAME, NAME_SELECT_MES)).select_by_visible_text(MES)
        print(f"Mes {MES} seleccionado.")
    except Exception:
        Select(driver.find_element(By.NAME, NAME_SELECT_MES)).select_by_value(MES)
    time.sleep(2)

    # Seleccionar Día (solo si se especificó)
    if DIA:
        try:
            Select(driver.find_element(By.NAME, NAME_SELECT_DIA)).select_by_visible_text(DIA)
        except Exception:
            Select(driver.find_element(By.NAME, NAME_SELECT_DIA)).select_by_value(DIA)
        time.sleep(1)

    print(f"Filtro aplicado: {ANIO}-{MES}" + (f"-{DIA}" if DIA else " (todo el mes)"))


def buscar_facturas(driver):
    wait = WebDriverWait(driver, 30)
    boton = wait.until(EC.element_to_be_clickable((By.ID, ID_BOTON_BUSCAR)))
    boton.click()
    print("Buscando facturas... esperando resultados.")

    wait.until(EC.presence_of_element_located((By.ID, ID_RESULTADOS)))
    time.sleep(4)


def descargar_todas(driver):

    wait = WebDriverWait(driver, 20)


    selector_descarga = "//span[contains(@class, 'glyphicon-file')]"


    # selector_descarga = "//span[contains(@class, 'glyphicon-cloud-download')]"

    botones_descarga = driver.find_elements(By.XPATH, selector_descarga)

    total = len(botones_descarga)
    if total == 0:
        print("No se encontraron facturas para descargar en este periodo.")
        print("Verifica que el selector de descarga sea correcto.")
        return

    print(f"\nSe encontraron {total} facturas. Iniciando descarga de PDFs...\n")

    descargadas = 0
    for i in range(total):
        try:
            # recargar

            botones = driver.find_elements(By.XPATH, selector_descarga)
            if i >= len(botones):
                break
            boton = botones[i]

            
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", boton)
            time.sleep(0.5)
            driver.execute_script("arguments[0].click();", boton)
            descargadas += 1
            print(f"  [{i+1}/{total}] PDF descargado.")
            
            time.sleep(2.5)
        except Exception as e:
            print(f"  [{i+1}/{total}] No se pudo descargar: {e}")
            continue

    print(f"\nListo. {descargadas} de {total} PDFs descargados en:")
    print(f"  {CARPETA_DESCARGAS}")

#Main

if __name__ == "__main__":
    print("=" * 55)
    print("  Descarga masiva de facturas del SAT")
    print("=" * 55)

    driver = crear_driver()
    try:
        login(driver)
        ir_a_facturas_recibidas(driver)
        aplicar_filtro_fecha(driver)
        buscar_facturas(driver)
        descargar_todas(driver)
    finally:
        input("\n>>> Presiona ENTER para cerrar el navegador... ")
        driver.quit()
