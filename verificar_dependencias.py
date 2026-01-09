"""
Script para verificar e instalar dependencias faltantes
"""

import subprocess
import sys

def instalar_paquete(paquete):
    """Instala un paquete usando pip"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", paquete, "--upgrade"])
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error instalando {paquete}: {e}")
        return False

def verificar_paquete(paquete):
    """Verifica si un paquete estÃ¡ instalado"""
    try:
        __import__(paquete)
        return True
    except ImportError:
        return False

print("="*60)
print("VERIFICACIÃ“N DE DEPENDENCIAS")
print("="*60)

# Verificar accelerate
print("\n1. Verificando accelerate...")
if verificar_paquete("accelerate"):
    import accelerate
    print(f"   âœ“ accelerate instalado (versiÃ³n: {accelerate.__version__})")
else:
    print("   âœ— accelerate NO estÃ¡ instalado")
    print("   Instalando accelerate...")
    if instalar_paquete("accelerate>=0.26.0"):
        print("   âœ“ accelerate instalado correctamente")
    else:
        print("   âœ— Error al instalar accelerate")
        print("   Intente manualmente: pip install accelerate>=0.26.0")

# Verificar otras dependencias crÃ­ticas
print("\n2. Verificando otras dependencias...")
dependencias = {
    "torch": "torch",
    "transformers": "transformers",
    "sklearn": "scikit-learn",
    "pandas": "pandas",
}

for modulo, paquete in dependencias.items():
    if verificar_paquete(modulo):
        print(f"   âœ“ {paquete} instalado")
    else:
        print(f"   âœ— {paquete} NO estÃ¡ instalado")

print("\n" + "="*60)
print("VERIFICACIÃ“N COMPLETADA")
print("="*60)

