"""
Script principal para entrenar el modelo
Ejecuta el pipeline completo: ingesta â†’ preprocesamiento â†’ entrenamiento â†’ evaluaciÃ³n
"""

import os
import sys

# AÃ±adir src al path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def main():
    print("="*70)
    print("PIPELINE COMPLETO DE ENTRENAMIENTO")
    print("="*70)
    
    # Paso 1: Ingesta de datos
    print("\n" + "="*70)
    print("PASO 1: INGESTA DE DATOS")
    print("="*70)
    from src.data_ingestion import main as ingesta_main
    try:
        ingesta_main()
    except Exception as e:
        print(f"Error en ingesta: {e}")
        return
    
    # Paso 2: Preprocesamiento
    print("\n" + "="*70)
    print("PASO 2: PREPROCESAMIENTO")
    print("="*70)
    from src.preprocessing import main as preprocessing_main
    try:
        preprocessing_main()
    except Exception as e:
        print(f"Error en preprocesamiento: {e}")
        return
    
    # Paso 3: Entrenamiento
    print("\n" + "="*70)
    print("PASO 3: ENTRENAMIENTO DEL MODELO")
    print("="*70)
    from src.model_training import main as training_main
    try:
        training_main()
    except Exception as e:
        print(f"Error en entrenamiento: {e}")
        return
    
    # Paso 4: EvaluaciÃ³n
    print("\n" + "="*70)
    print("PASO 4: EVALUACIÃ“N DEL MODELO")
    print("="*70)
    from src.evaluation import main as evaluation_main
    try:
        evaluation_main()
    except Exception as e:
        print(f"Error en evaluaciÃ³n: {e}")
        return
    
    print("\n" + "="*70)
    print("âœ“ PIPELINE COMPLETADO EXITOSAMENTE")
    print("="*70)
    print("\nAhora puede ejecutar la interfaz grÃ¡fica con:")
    print("  python gui.py")


if __name__ == '__main__':
    main()

