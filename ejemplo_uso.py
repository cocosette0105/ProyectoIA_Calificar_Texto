"""
Script de ejemplo para usar el clasificador programÃ¡ticamente
"""

import os
import sys

# AÃ±adir src al path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.prediction import ClasificadorTextosClasicos


def main():
    """Ejemplo de uso del clasificador"""
    
    print("="*60)
    print("EJEMPLO DE USO DEL CLASIFICADOR")
    print("="*60)
    
    try:
        # Cargar clasificador
        print("\nCargando modelo...")
        clasificador = ClasificadorTextosClasicos()
        
        # Textos de ejemplo para cada categorÃ­a
        ejemplos = [
            {
                "texto": """
                La virtud es el camino hacia la excelencia humana. 
                Solo mediante la prÃ¡ctica constante de la aretÃ© podemos alcanzar 
                la plenitud de nuestras capacidades y realizar nuestro potencial.
                """,
                "categoria_esperada": "AretÃ©"
            },
            {
                "texto": """
                El rey gobernaba con mano firme sobre sus sÃºbditos. 
                La polÃ­tica del estado se basaba en el poder absoluto 
                y la sumisiÃ³n de los ciudadanos a la autoridad.
                """,
                "categoria_esperada": "Poder y PolÃ­tica"
            },
            {
                "texto": """
                Los dioses observaban desde el Olimpo las acciones de los mortales. 
                Zeus decidÃ­a el destino de los hombres segÃºn su voluntad divina, 
                mientras los humanos ofrecÃ­an sacrificios para ganar su favor.
                """,
                "categoria_esperada": "RelaciÃ³n entre Humanos y Dioses"
            }
        ]
        
        # Clasificar cada ejemplo
        print("\n" + "="*60)
        print("CLASIFICACIÃ“N DE EJEMPLOS")
        print("="*60)
        
        for i, ejemplo in enumerate(ejemplos, 1):
            texto = ejemplo["texto"].strip()
            categoria_esperada = ejemplo["categoria_esperada"]
            
            print(f"\n--- Ejemplo {i} ---")
            print(f"Texto: {texto[:80]}...")
            print(f"CategorÃ­a esperada: {categoria_esperada}")
            
            # Realizar predicciÃ³n
            categoria, confianza, probabilidades = clasificador.predecir(
                texto, return_probs=True
            )
            
            print(f"\nResultado:")
            print(f"  CategorÃ­a predicha: {categoria}")
            print(f"  Confianza: {confianza*100:.2f}%")
            
            # Mostrar todas las probabilidades
            print(f"\n  Probabilidades:")
            for cat, prob in sorted(probabilidades.items(), key=lambda x: x[1], reverse=True):
                barra = "â–ˆ" * int(prob * 20)
                print(f"    {cat:35s} {prob*100:5.2f}% {barra}")
            
            # Verificar si coincide
            if categoria == categoria_esperada:
                print(f"  âœ“ Correcto!")
            else:
                print(f"  âœ— No coincide (esperado: {categoria_esperada})")
        
        print("\n" + "="*60)
        print("âœ“ Ejemplo completado")
        print("="*60)
        
    except FileNotFoundError:
        print("\nâš  Error: No se encuentra el modelo entrenado.")
        print("   Ejecute primero: python train.py")
    except Exception as e:
        print(f"\nâœ— Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()

