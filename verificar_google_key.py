import requests
import json
import sys

# Forzar salida en UTF-8 si es posible
if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def verificar_api_key(api_key):
    """
    Verifica si una API Key de Google (Gemini) es valida y si tiene cuota.
    """
    print(f"Iniciando verificacion de API Key...")
    
    # 1. Verificar validez basica listando modelos
    url_models = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    
    try:
        response_models = requests.get(url_models)
        
        if response_models.status_code != 200:
            print(f"[ERROR] La API Key no es valida o ha sido restringida.")
            print(f"Codigo de estado: {response_models.status_code}")
            print(f"Detalle: {response_models.text}")
            return False
        
        data_models = response_models.json()
        models = [m['name'] for m in data_models.get('models', [])]
        print(f"[OK] La API Key es VALIDA. Modelos disponibles: {len(models)}")
        
        # Elegir un modelo que soporte generateContent
        model_to_test = None
        for m in data_models.get('models', []):
            if 'generateContent' in m.get('supportedGenerationMethods', []):
                model_to_test = m['name']
                break
        
        if not model_to_test:
            print("[ERROR] No se encontro ningun modelo que soporte generacion de contenido.")
            return False

        print(f"\nProbando generacion con {model_to_test}...")
        url_gen = f"https://generativelanguage.googleapis.com/v1beta/{model_to_test}:generateContent?key={api_key}"
        
        payload = {
            "contents": [
                {
                    "parts": [{"text": "Responde solo con la palabra OK si recibes este mensaje."}]
                }
            ]
        }
        
        response_gen = requests.post(url_gen, json=payload, headers={"Content-Type": "application/json"})
        
        if response_gen.status_code == 200:
            result = response_gen.json()
            try:
                texto_respuesta = result['candidates'][0]['content']['parts'][0]['text']
                print(f"[OK] La API Key tiene cuota/creditos disponibles.")
                print(f"Respuesta del modelo: {texto_respuesta.strip()}")
                return True
            except (KeyError, IndexError):
                print(f"[WARN] La key es valida, pero la respuesta no tiene el formato esperado.")
                return True
        else:
            print(f"[ERROR] Error de cuota o creditos: La key es valida pero no puede generar.")
            print(f"Codigo: {response_gen.status_code}")
            print(f"Detalle: {response_gen.text}")
            return False
            
    except Exception as e:
        print(f"[ERROR] Error inesperado: {str(e)}")
        return False

if __name__ == "__main__":
    # API KEY proporcionada por el usuario
    MY_API_KEY = "AIzaSyD-xTXVcWF1ERAyzvRP_kMdUq8pAQ_lSsc"
    
    verificar_api_key(MY_API_KEY)
