"""
Módulo de Predicción CORREGIDO
Arregla el problema al cargar el modelo
"""

import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import pickle
import os
import re
import glob


def limpiar_texto(texto):
    """Limpia el texto de entrada"""
    if not isinstance(texto, str):
        texto = str(texto)
    
    texto = texto.lower()
    texto = re.sub(r'[^\w\sáéíóúñü.,;:!?¿¡]', ' ', texto)
    texto = re.sub(r'\s+', ' ', texto)
    texto = texto.strip()
    
    return texto


class ClasificadorTextosClasicos:
    """Clasificador de textos clásicos"""
    
    def __init__(self, model_dir='models/clasificador_textos_clasicos'):
        """Inicializa el clasificador cargando el modelo entrenado"""
        self.model_dir = model_dir
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = None
        self.tokenizer = None
        self.label_encoder = None
        self.max_length = 256
        
        self._cargar_modelo()
    
    def _cargar_modelo(self):
        """Carga el modelo, tokenizer y label encoder - VERSIÓN CORREGIDA"""
        
        # Verificar que el directorio existe
        if not os.path.exists(self.model_dir):
            raise FileNotFoundError(
                f"No se encuentra el modelo en {self.model_dir}. "
                "Ejecute primero el entrenamiento: python train.py"
            )
        
        # Buscar checkpoints
        checkpoints = glob.glob(os.path.join(self.model_dir, 'checkpoint-*'))
        
        model_path = None
        
        if checkpoints:
            # Ordenar por número de checkpoint
            checkpoint_nums = []
            for c in checkpoints:
                try:
                    num = int(os.path.basename(c).split('-')[-1])
                    # Verificar que el checkpoint tenga los archivos necesarios
                    config_path = os.path.join(c, 'config.json')
                    if os.path.exists(config_path):
                        checkpoint_nums.append((num, c))
                except (ValueError, IndexError):
                    continue
            
            if checkpoint_nums:
                checkpoint_nums.sort(key=lambda x: x[0])
                model_path = checkpoint_nums[-1][1]
                print(f"Cargando modelo desde checkpoint: {model_path}")
        
        # Si no hay checkpoint válido, usar directorio base
        if model_path is None:
            config_path = os.path.join(self.model_dir, 'config.json')
            if os.path.exists(config_path):
                model_path = self.model_dir
                print(f"Cargando modelo desde directorio base: {model_path}")
            else:
                raise FileNotFoundError(
                    f"No se encuentra config.json en {self.model_dir}. "
                    "Ejecute primero: python train.py"
                )
        
        # Cargar tokenizer y modelo
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(model_path)
            self.model = AutoModelForSequenceClassification.from_pretrained(model_path)
            self.model.to(self.device)
            self.model.eval()
            print("✓ Modelo y tokenizer cargados correctamente")
        except Exception as e:
            print(f"Error al cargar desde {model_path}: {e}")
            # Intentar cargar desde el directorio base como fallback
            if model_path != self.model_dir:
                print(f"Intentando cargar desde directorio base: {self.model_dir}")
                self.tokenizer = AutoTokenizer.from_pretrained(self.model_dir)
                self.model = AutoModelForSequenceClassification.from_pretrained(self.model_dir)
                self.model.to(self.device)
                self.model.eval()
                print("✓ Modelo cargado desde directorio base")
        
        # Cargar label encoder
        label_encoder_path = os.path.join(self.model_dir, 'label_encoder.pkl')
        if not os.path.exists(label_encoder_path):
            raise FileNotFoundError(
                f"No se encuentra label_encoder.pkl en {self.model_dir}"
            )
        
        with open(label_encoder_path, 'rb') as f:
            self.label_encoder = pickle.load(f)
        
        print(f"✓ Clasificador listo: {len(self.label_encoder.classes_)} categorías")
    
    def predecir(self, texto, return_probs=False):
        """
        Realiza una predicción sobre un texto
        
        Args:
            texto: Texto a clasificar
            return_probs: Si True, retorna también las probabilidades
        
        Returns:
            Si return_probs=False: (categoria, confianza)
            Si return_probs=True: (categoria, confianza, probabilidades_dict)
        """
        # Limpiar texto
        texto_limpio = limpiar_texto(texto)
        
        # Tokenizar
        encoding = self.tokenizer(
            texto_limpio,
            truncation=True,
            padding='max_length',
            max_length=self.max_length,
            return_tensors='pt'
        )
        
        encoding = {k: v.to(self.device) for k, v in encoding.items()}
        
        # Predecir
        with torch.no_grad():
            outputs = self.model(**encoding)
            logits = outputs.logits
            probs = torch.softmax(logits, dim=-1)
            predicted_class = torch.argmax(probs, dim=-1).item()
            confidence = probs[0][predicted_class].item()
        
        # Decodificar categoría
        categoria = self.label_encoder.inverse_transform([predicted_class])[0]
        
        if return_probs:
            # Obtener probabilidades para todas las clases
            probs_dict = {}
            for i, cat in enumerate(self.label_encoder.classes_):
                probs_dict[cat] = probs[0][i].item()
            
            return categoria, confidence, probs_dict
        
        return categoria, confidence


def main():
    """Función de prueba"""
    try:
        print("="*60)
        print("PRUEBA DEL CLASIFICADOR")
        print("="*60)
        
        clasificador = ClasificadorTextosClasicos()
        
        # Textos de ejemplo
        ejemplos = [
            "La virtud es el camino hacia la excelencia humana. Solo mediante la práctica constante de la areté podemos alcanzar la plenitud de nuestras capacidades.",
            "El rey gobernaba con mano firme sobre sus súbditos. La política del estado se basaba en el poder absoluto y la sumisión de los ciudadanos a la autoridad.",
            "Los dioses observaban desde el Olimpo las acciones de los mortales. Zeus decidía el destino de los hombres según su voluntad divina."
        ]
        
        categorias_esperadas = ["Areté", "Poder y Política", "Relación entre Humanos y Dioses"]
        
        print("\n" + "="*60)
        print("CLASIFICANDO EJEMPLOS")
        print("="*60)
        
        for i, (texto, esperada) in enumerate(zip(ejemplos, categorias_esperadas), 1):
            print(f"\n--- Ejemplo {i} ---")
            print(f"Texto: {texto[:60]}...")
            print(f"Esperado: {esperada}")
            
            categoria, confianza, probs = clasificador.predecir(texto, return_probs=True)
            
            print(f"\nResultado:")
            print(f"  Categoría: {categoria}")
            print(f"  Confianza: {confianza*100:.2f}%")
            print(f"  {'✓ Correcto' if categoria == esperada else '✗ Incorrecto'}")
            
            print(f"\n  Probabilidades:")
            for cat, prob in sorted(probs.items(), key=lambda x: x[1], reverse=True):
                barra = "█" * int(prob * 20)
                print(f"    {cat:40s} {prob*100:5.2f}% {barra}")
        
        print("\n" + "="*60)
        print("✓ Prueba completada")
        print("="*60)
        
    except FileNotFoundError as e:
        print(f"\n⚠ Error: {e}")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()