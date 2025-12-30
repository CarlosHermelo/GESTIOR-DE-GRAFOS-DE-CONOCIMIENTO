#!/usr/bin/env python3
"""Script para verificar modelos disponibles en Gemini API."""

import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("ERROR: GOOGLE_API_KEY no configurado")
    exit(1)

genai.configure(api_key=api_key)

print("="*60)
print("MODELOS GEMINI DISPONIBLES")
print("="*60)

for model in genai.list_models():
    if 'generateContent' in model.supported_generation_methods:
        print(f"\n✓ {model.name}")
        print(f"  Display: {model.display_name}")
        print(f"  Métodos: {', '.join(model.supported_generation_methods)}")
