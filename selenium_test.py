"""
Script de prueba funcional automatizada usando Selenium (Python).

Flujo que prueba:
- Abrir la UI Angular (http://localhost:4200)
- Rellenar formulario de maestro
- Enviar
- Validar que el maestro aparece en la lista

Requisitos:
- Backend escuchando en http://localhost:8081
- Frontend Angular ejecutando en http://localhost:4200 (ng serve)
- Chrome browser instalado
"""
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time
import sys
import os


def get_chrome_driver(headless=False):
    """Intenta obtener ChromeDriver de diferentes maneras"""
    options = Options()
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1920,1080')
    
    # Solo agregar headless si se solicita
    if headless:
        options.add_argument('--headless')
    
    # Hacer el navegador más lento para mejor visualización
    options.add_experimental_option("useAutomationExtension", False)
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    
    # Método 1: Usar webdriver-manager
    try:
        from webdriver_manager.chrome import ChromeDriverManager
        service = Service(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=options)
    except Exception as e:
        print(f"⚠️ WebDriver Manager falló: {e}")
    
    # Método 2: Usar PATH del sistema
    try:
        return webdriver.Chrome(options=options)
    except Exception as e:
        print(f"⚠️ Chrome desde PATH falló: {e}")
    
    # Método 3: Buscar en ubicaciones comunes de Windows
    common_paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    
    for chrome_path in common_paths:
        if os.path.exists(chrome_path):
            try:
                options.binary_location = chrome_path
                return webdriver.Chrome(options=options)
            except Exception as e:
                print(f"⚠️ Chrome desde {chrome_path} falló: {e}")
    
    raise Exception("❌ No se pudo inicializar ChromeDriver. Instala Chrome o verifica la configuración.")


def run_test(headless=False):
    driver = None
    try:
        print("🚀 Iniciando prueba funcional automatizada...")
        print("📍 Backend: http://localhost:8081")
        print("📍 Frontend: http://localhost:4200")
        if not headless:
            print("👁️ Modo visual activado - podrás ver el navegador en acción")
        
        driver = get_chrome_driver(headless=headless)
        wait = WebDriverWait(driver, 15)
        
        url = 'http://localhost:4200'
        print(f'🌐 Abriendo {url}')
        driver.get(url)
        time.sleep(2)  # Pausa para ver la página cargando

        # Esperar a que la página Angular cargue completamente
        print("⏳ Esperando que la aplicación Angular cargue...")
        wait.until(EC.presence_of_element_located((By.TAG_NAME, 'app-teacher-form')))
        time.sleep(1)  # Pausa adicional para estabilidad
        
        # Rellenar formulario
        print("📝 Buscando campos del formulario...")
        wait.until(EC.presence_of_element_located((By.ID, 'name')))
        name_input = driver.find_element(By.ID, 'name')
        subject_input = driver.find_element(By.ID, 'subject')
        submit_button = driver.find_element(By.CSS_SELECTOR, 'app-teacher-form button[type="submit"]')

        test_name = f'Test Maestro {int(time.time())}'
        test_subject = 'Matemáticas'
        
        print(f'✏️ Rellenando formulario con: {test_name}, {test_subject}')
        
        # Limpiar y rellenar campo nombre (más lento)
        print("📝 Rellenando campo 'Nombre'...")
        name_input.clear()
        time.sleep(0.5)  # Pausa después de limpiar
        
        # Escribir nombre caracter por caracter para efecto visual
        for char in test_name:
            name_input.send_keys(char)
            time.sleep(0.1)  # 100ms entre caracteres
        
        time.sleep(1)  # Pausa antes del siguiente campo
        
        print("📝 Rellenando campo 'Asignatura'...")
        subject_input.clear()
        time.sleep(0.5)  # Pausa después de limpiar
        
        # Escribir asignatura caracter por caracter
        for char in test_subject:
            subject_input.send_keys(char)
            time.sleep(0.1)  # 100ms entre caracteres
        
        time.sleep(1)  # Pausa antes de enviar
        
        print("📤 Enviando formulario...")
        time.sleep(0.5)  # Pausa antes de hacer clic
        submit_button.click()
        time.sleep(1)  # Pausa después del clic

        # Esperar y comprobar que aparece en la lista
        print("⏳ Esperando respuesta del backend y actualización de la lista...")
        time.sleep(4)  # Esperar más tiempo para ver la actualización
        
        list_selector = (By.CSS_SELECTOR, 'app-teacher-list ul li')
        wait.until(EC.presence_of_element_located(list_selector))
        items = driver.find_elements(*list_selector)
        texts = [item.text for item in items]
        print(f'📋 Items en lista ({len(items)} encontrados): {texts}')

        # Verificar que el maestro aparece en la lista
        found = any(test_name in text and test_subject in text for text in texts)
        
        if found:
            print('✅ Prueba finalizada: ÉXITO')
            print(f'✅ Maestro "{test_name}" encontrado en la lista')
        else:
            raise AssertionError(f'❌ El maestro "{test_name}" no apareció en la lista. Lista actual: {texts}')

    except Exception as e:
        print(f'❌ Prueba falló: {str(e)}')
        # Capturar screenshot en caso de error
        if driver:
            try:
                screenshot_path = os.path.join(os.path.dirname(__file__), 'selenium_error.png')
                driver.save_screenshot(screenshot_path)
                print(f'📸 Screenshot guardado en: {screenshot_path}')
            except Exception as ss_error:
                print(f'⚠️ No se pudo guardar screenshot: {ss_error}')
        
        # Re-lanzar el error para que el test falle
        raise
        
    finally:
        if driver:
            print("🔚 Cerrando navegador...")
            driver.quit()


if __name__ == '__main__':
    import sys
    
    # Verificar si se quiere ejecutar en modo headless
    headless_mode = '--headless' in sys.argv or '-h' in sys.argv
    
    try:
        run_test(headless=headless_mode)
        print("\n🎉 ¡Todas las pruebas pasaron exitosamente!")
        sys.exit(0)
    except Exception as e:
        print(f"\n💥 La prueba falló: {e}")
        sys.exit(1)
