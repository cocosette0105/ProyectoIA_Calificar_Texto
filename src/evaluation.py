"""
Módulo de Evaluación CORREGIDO
Arregla el problema al cargar el modelo desde checkpoint
"""

import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from sklearn.metrics import (
    confusion_matrix,
    classification_report,
    precision_score,
    recall_score,
    f1_score,
    accuracy_score
)
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import pickle
import os
from tqdm import tqdm
import glob


def cargar_modelo(model_dir='models/clasificador_textos_clasicos'):
    """Carga el modelo y tokenizer entrenados - VERSIÓN CORREGIDA"""
    
    # Buscar checkpoints
    checkpoints = glob.glob(os.path.join(model_dir, 'checkpoint-*'))
    
    model_path = None
    
    if checkpoints:
        # Ordenar por número de checkpoint
        checkpoint_nums = []
        for c in checkpoints:
            try:
                num = int(os.path.basename(c).split('-')[-1])
                # Verificar que el checkpoint tenga los archivos necesarios
                if os.path.exists(os.path.join(c, 'config.json')):
                    checkpoint_nums.append((num, c))
            except ValueError:
                continue
        
        if checkpoint_nums:
            checkpoint_nums.sort(key=lambda x: x[0])
            model_path = checkpoint_nums[-1][1]
            print(f"Cargando modelo desde checkpoint: {model_path}")
    
    # Si no hay checkpoint válido, usar directorio base
    if model_path is None:
        if os.path.exists(os.path.join(model_dir, 'config.json')):
            model_path = model_dir
            print(f"Cargando modelo desde directorio base: {model_path}")
        else:
            raise FileNotFoundError(
                f"No se encuentra el modelo en {model_dir}. "
                "Ejecute primero: python train.py"
            )
    
    # Cargar tokenizer y modelo
    try:
        tokenizer = AutoTokenizer.from_pretrained(model_path)
        model = AutoModelForSequenceClassification.from_pretrained(model_path)
        model.eval()
        print("✓ Modelo y tokenizer cargados correctamente")
    except Exception as e:
        print(f"Error al cargar desde {model_path}: {e}")
        # Intentar cargar desde el directorio base como fallback
        if model_path != model_dir:
            print(f"Intentando cargar desde directorio base: {model_dir}")
            tokenizer = AutoTokenizer.from_pretrained(model_dir)
            model = AutoModelForSequenceClassification.from_pretrained(model_dir)
            model.eval()
    
    # Cargar label encoder
    label_encoder_path = os.path.join(model_dir, 'label_encoder.pkl')
    if not os.path.exists(label_encoder_path):
        raise FileNotFoundError(
            f"No se encuentra label_encoder.pkl en {model_dir}"
        )
    
    with open(label_encoder_path, 'rb') as f:
        label_encoder = pickle.load(f)
    
    print(f"✓ Label encoder cargado: {label_encoder.classes_}")
    
    return model, tokenizer, label_encoder


def predecir_batch(model, tokenizer, textos, device, batch_size=16, max_length=256):
    """Realiza predicciones en batch"""
    model.to(device)
    predictions = []
    
    for i in tqdm(range(0, len(textos), batch_size), desc="Prediciendo"):
        batch_textos = textos[i:i+batch_size]
        
        encoding = tokenizer(
            batch_textos,
            truncation=True,
            padding='max_length',
            max_length=max_length,
            return_tensors='pt'
        )
        
        encoding = {k: v.to(device) for k, v in encoding.items()}
        
        with torch.no_grad():
            outputs = model(**encoding)
            logits = outputs.logits
            batch_predictions = torch.argmax(logits, dim=-1).cpu().numpy()
            predictions.extend(batch_predictions)
    
    return np.array(predictions)


def evaluar_modelo(model_dir='models/clasificador_textos_clasicos'):
    """Evalúa el modelo en el conjunto de prueba"""
    print("="*60)
    print("EVALUACIÓN DEL MODELO")
    print("="*60)
    
    # Verificar que existe el modelo
    if not os.path.exists(model_dir):
        print(f"⚠ Error: No se encuentra el modelo en {model_dir}")
        print("   Ejecute primero: python train.py")
        return None
    
    # Cargar modelo
    print("\n1. Cargando modelo...")
    try:
        model, tokenizer, label_encoder = cargar_modelo(model_dir)
    except Exception as e:
        print(f"✗ Error al cargar modelo: {e}")
        import traceback
        traceback.print_exc()
        return None
    
    # Cargar datos de prueba
    print("\n2. Cargando datos de prueba...")
    test_csv = 'database/test.csv'
    if not os.path.exists(test_csv):
        print(f"⚠ Error: No se encuentra {test_csv}")
        print("   Ejecute primero: python train.py")
        return None
    
    test_df = pd.read_csv(test_csv)
    print(f"   ✓ Cargados {len(test_df)} ejemplos de prueba")
    
    # Preparar etiquetas reales
    y_true = label_encoder.transform(test_df['categoria'])
    
    # Realizar predicciones
    print("\n3. Realizando predicciones...")
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"   Usando: {device}")
    
    textos = test_df['texto_limpio'].values.tolist()
    y_pred = predecir_batch(model, tokenizer, textos, device, max_length=256)
    
    # Calcular métricas
    print("\n4. Calculando métricas...")
    
    accuracy = accuracy_score(y_true, y_pred)
    precision = precision_score(y_true, y_pred, average='weighted', zero_division=0)
    recall = recall_score(y_true, y_pred, average='weighted', zero_division=0)
    f1 = f1_score(y_true, y_pred, average='weighted', zero_division=0)
    
    # Métricas por clase
    precision_per_class = precision_score(y_true, y_pred, average=None, zero_division=0)
    recall_per_class = recall_score(y_true, y_pred, average=None, zero_division=0)
    f1_per_class = f1_score(y_true, y_pred, average=None, zero_division=0)
    
    # Mostrar resultados
    print("\n" + "="*60)
    print("RESULTADOS DE EVALUACIÓN")
    print("="*60)
    
    print(f"\n📊 MÉTRICAS GLOBALES:")
    print(f"   Accuracy:  {accuracy:.4f} ({accuracy*100:.2f}%)")
    print(f"   Precision: {precision:.4f} ({precision*100:.2f}%)")
    print(f"   Recall:    {recall:.4f} ({recall*100:.2f}%)")
    print(f"   F1-Score:  {f1:.4f} ({f1*100:.2f}%)")
    
    print(f"\n📊 MÉTRICAS POR CLASE:")
    categorias = label_encoder.classes_
    for i, cat in enumerate(categorias):
        print(f"\n   {cat}:")
        print(f"      Precision: {precision_per_class[i]:.4f} ({precision_per_class[i]*100:.2f}%)")
        print(f"      Recall:    {recall_per_class[i]:.4f} ({recall_per_class[i]*100:.2f}%)")
        print(f"      F1-Score:  {f1_per_class[i]:.4f} ({f1_per_class[i]*100:.2f}%)")
    
    # Verificar criterio de aceptación
    print(f"\n{'='*60}")
    if f1 >= 0.8:
        print(f"✅ CRITERIO DE ACEPTACIÓN CUMPLIDO")
        print(f"   F1-Score ({f1:.4f}) >= 0.8")
    else:
        print(f"⚠ CRITERIO DE ACEPTACIÓN NO CUMPLIDO")
        print(f"   F1-Score ({f1:.4f}) < 0.8")
    print("="*60)
    
    # Matriz de confusión
    print("\n5. Generando matriz de confusión...")
    cm = confusion_matrix(y_true, y_pred, labels=range(len(categorias)))
    
    # Visualizar matriz de confusión
    plt.figure(figsize=(10, 8))
    sns.heatmap(
        cm,
        annot=True,
        fmt='d',
        cmap='Blues',
        xticklabels=categorias,
        yticklabels=categorias,
        cbar_kws={'label': 'Cantidad'}
    )
    plt.title('Matriz de Confusión', fontsize=16, fontweight='bold')
    plt.ylabel('Etiqueta Real', fontsize=12)
    plt.xlabel('Etiqueta Predicha', fontsize=12)
    plt.tight_layout()
    
    # Guardar matriz
    os.makedirs('models', exist_ok=True)
    plt.savefig('models/matriz_confusion.png', dpi=300, bbox_inches='tight')
    print("   ✓ Matriz guardada en: models/matriz_confusion.png")
    plt.close()
    
    # Reporte de clasificación
    print("\n6. Generando reporte de clasificación...")
    report = classification_report(
        y_true,
        y_pred,
        target_names=categorias,
        output_dict=True
    )
    
    # Guardar reporte
    report_df = pd.DataFrame(report).transpose()
    report_df.to_csv('models/reporte_clasificacion.csv')
    print("   ✓ Reporte guardado en: models/reporte_clasificacion.csv")
    
    # Mostrar reporte
    print("\n" + "="*60)
    print("REPORTE DE CLASIFICACIÓN")
    print("="*60)
    print(classification_report(y_true, y_pred, target_names=categorias))
    
    return {
        'accuracy': accuracy,
        'precision': precision,
        'recall': recall,
        'f1_score': f1,
        'confusion_matrix': cm,
        'classification_report': report
    }


def main():
    """Función principal de evaluación"""
    resultados = evaluar_modelo()
    
    if resultados:
        print("\n" + "="*60)
        print("✓ EVALUACIÓN COMPLETADA")
        print("="*60)
        print(f"\nF1-Score final: {resultados['f1_score']:.4f}")
    else:
        print("\n" + "="*60)
        print("✗ EVALUACIÓN FALLÓ")
        print("="*60)


if __name__ == '__main__':
    main()