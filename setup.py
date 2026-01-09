#!/usr/bin/env python3
"""
Script de Configuración Inicial del Proyecto
Verifica y prepara el entorno para el entrenamiento
"""

import os
import sys
import subprocess

def print_header(texto):
    """Imprime un encabezado formateado"""
    print("\n" + "="*70)
    print(texto.center(70))
    print("="*70 + "\n")

def verificar_python():
    """Verifica la versión de Python"""
    print("1. Verificando versión de Python...")
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print(f"   ✓ Python {version.major}.{version.minor}.{version.micro} (OK)")
        return True
    else:
        print(f"   ✗ Python {version.major}.{version.minor}.{version.micro}")
        print("   Se requiere Python 3.8 o superior")
        return False

def verificar_directorios():
    """Verifica y crea directorios necesarios"""
    print("\n2. Verificando estructura de directorios...")
    directorios = ['Dataset', 'database', 'models', 'src']
    
    for directorio in directorios:
        if os.path.exists(directorio):
            print(f"   ✓ {directorio}/ existe")
        else:
            os.makedirs(directorio, exist_ok=True)
            print(f"   ✓ {directorio}/ creado")
    
    return True

def verificar_dataset():
    """Verifica que existan archivos Excel en Dataset"""
    print("\n3. Verificando archivos de datos...")
    dataset_dir = 'Dataset'
    
    if not os.path.exists(dataset_dir):
        print(f"   ✗ No existe el directorio {dataset_dir}/")
        return False
    
    archivos_xlsx = [f for f in os.listdir(dataset_dir) if f.endswith('.xlsx')]
    
    if len(archivos_xlsx) == 0:
        print(f"   ✗ No se encontraron archivos .xlsx en {dataset_dir}/")
        print("   Por favor, coloque sus archivos Excel en esta carpeta")
        return False
    
    print(f"   ✓ Encontrados {len(archivos_xlsx)} archivos Excel")
    for archivo in archivos_xlsx[:5]:  # Mostrar primeros 5
        print(f"      - {archivo}")
    if len(archivos_xlsx) > 5:
        print(f"      ... y {len(archivos_xlsx) - 5} más")
    
    return True

def verificar_dependencias():
    """Verifica que las dependencias estén instaladas"""
    print("\n4. Verificando dependencias de Python...")
    
    dependencias = {
        'pandas': 'pandas',
        'torch': 'torch',
        'transformers': 'transformers',
        'sklearn': 'scikit-learn',
        'sqlalchemy': 'sqlalchemy',
        'openpyxl': 'openpyxl',
    }
    
    faltantes = []
    
    for modulo, paquete in dependencias.items():
        try:
            __import__(modulo)
            print(f"   ✓ {paquete} instalado")
        except ImportError:
            print(f"   ✗ {paquete} NO instalado")
            faltantes.append(paquete)
    
    if faltantes:
        print(f"\n   ⚠ Faltan {len(faltantes)} dependencias")
        print("   Ejecute: pip install -r requirements.txt")
        return False
    
    return True

def verificar_gpu():
    """Verifica disponibilidad de GPU"""
    print("\n5. Verificando hardware...")
    
    try:
        import torch
        if torch.cuda.is_available():
            print(f"   ✓ GPU disponible: {torch.cuda.get_device_name(0)}")
            print(f"   ✓ CUDA versión: {torch.version.cuda}")
            print("   El entrenamiento será rápido (~10-30 min)")
        else:
            print("   ⚠ GPU no disponible")
            print("   Se usará CPU (entrenamiento más lento ~1-3 horas)")
    except ImportError:
        print("   ⚠ No se pudo verificar GPU (PyTorch no instalado)")
    
    return True

def verificar_modulos_src():
    """Verifica que los módulos de src existan"""
    print("\n6. Verificando módulos del proyecto...")
    
    modulos = [
        'data_ingestion.py',
        'preprocessing.py',
        'model_training.py',
        'evaluation.py',
        'prediction.py',
        'gui.py'
    ]
    
    src_dir = 'src'
    todos_presentes = True
    
    for modulo in modulos:
        ruta = os.path.join(src_dir, modulo)
        if os.path.exists(ruta):
            print(f"   ✓ {modulo}")
        else:
            print(f"   ✗ {modulo} NO encontrado")
            todos_presentes = False
    
    return todos_presentes

def main():
    """Función principal de configuración"""
    print_header("CONFIGURACIÓN INICIAL DEL PROYECTO")
    print("Clasificador Semántico de Textos Clásicos")
    
    # Lista de verificaciones
    verificaciones = [
        ("Python", verificar_python),
        ("Directorios", verificar_directorios),
        ("Dataset", verificar_dataset),
        ("Dependencias", verificar_dependencias),
        ("Hardware", verificar_gpu),
        ("Módulos", verificar_modulos_src),
    ]
    
    resultados = []
    for nombre, funcion in verificaciones:
        try:
            resultado = funcion()
            resultados.append((nombre, resultado))
        except Exception as e:
            print(f"\n   ✗ Error en verificación de {nombre}: {e}")
            resultados.append((nombre, False))
    
    # Resumen
    print_header("RESUMEN DE CONFIGURACIÓN")
    
    todos_ok = all(resultado for _, resultado in resultados)
    
    for nombre, resultado in resultados:
        status = "✓ OK" if resultado else "✗ ERROR"
        print(f"   {status:8} | {nombre}")
    
    print("\n" + "="*70)
    
    if todos_ok:
        print("\n✅ Configuración completa. El proyecto está listo para usar.")
        print("\nPróximos pasos:")
        print("   1. Ejecute: python train.py")
        print("   2. Espere a que termine el entrenamiento")
        print("   3. Ejecute: python gui.py")
    else:
        print("\n⚠️  Hay problemas que deben resolverse antes de continuar.")
        print("\nRevisiones recomendadas:")
        for nombre, resultado in resultados:
            if not resultado:
                if nombre == "Dataset":
                    print(f"   - Coloque archivos Excel en Dataset/")
                elif nombre == "Dependencias":
                    print(f"   - Ejecute: pip install -r requirements.txt")
                elif nombre == "Módulos":
                    print(f"   - Verifique que todos los archivos estén en src/")
    
    print("\n" + "="*70 + "\n")


if __name__ == '__main__':
    main()
