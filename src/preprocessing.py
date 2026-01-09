"""
Módulo de Preprocesamiento CORREGIDO
Asegura que detecte las 3 categorías correctamente
"""

import re
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sklearn.model_selection import train_test_split
import pandas as pd
import numpy as np

# Importar modelo de BD
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
from data_ingestion import TextoClasico


def limpiar_texto(texto):
    """Limpia y normaliza el texto"""
    if not isinstance(texto, str):
        texto = str(texto)
    
    texto = texto.lower()
    texto = re.sub(r'[^\w\sáéíóúñü.,;:!?¿¡]', ' ', texto)
    texto = re.sub(r'\s+', ' ', texto)
    texto = texto.strip()
    
    return texto


def normalizar_categorias(categoria):
    """Normaliza nombres de categorías - VERSIÓN CORREGIDA"""
    if not isinstance(categoria, str):
        categoria = str(categoria)
    
    cat_lower = categoria.lower().strip()
    
    # Remover prefijos comunes
    cat_lower = re.sub(r'^(etiqueta|label|categoria|category|clase|tipo)\s*:?\s*', '', cat_lower)
    cat_lower = cat_lower.strip()
    
    # Mapeo EXACTO - orden importa
    if 'areté' in cat_lower or 'arete' in cat_lower:
        return 'Areté'
    elif 'relación' in cat_lower or 'relacion' in cat_lower or \
         ('humano' in cat_lower and 'dios' in cat_lower) or \
         ('hombre' in cat_lower and 'dios' in cat_lower):
        return 'Relación entre Humanos y Dioses'
    elif 'poder' in cat_lower or 'política' in cat_lower or 'politica' in cat_lower:
        return 'Poder y Política'
    
    # Si no coincide, mantener original capitalizado
    return categoria.strip().title()


def cargar_datos_desde_db(db_path='database/textos_clasicos.db'):
    """Carga datos desde la base de datos"""
    engine = create_engine(f'sqlite:///{db_path}')
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        registros = session.query(TextoClasico).all()
        datos = []
        
        for reg in registros:
            datos.append({
                'texto': reg.texto,
                'categoria': reg.categoria
            })
        
        return pd.DataFrame(datos)
    finally:
        session.close()


def balancear_clases(df, estrategia='oversample', random_state=42):
    """Balancea las clases del dataset"""
    print("\n" + "="*60)
    print("BALANCEO DE CLASES")
    print("="*60)
    
    print("\nDistribución original:")
    distribucion = df['categoria'].value_counts()
    print(distribucion)
    
    if estrategia == 'none':
        print("\n✓ Sin balanceo aplicado")
        return df
    
    min_count = distribucion.min()
    max_count = distribucion.max()
    
    print(f"\nClase minoritaria: {min_count} muestras")
    print(f"Clase mayoritaria: {max_count} muestras")
    print(f"Ratio de desbalance: {max_count/min_count:.2f}:1")
    
    if estrategia == 'oversample':
        # Sobremuestreo: replicar muestras de clases minoritarias
        grupos = []
        for categoria, grupo in df.groupby('categoria'):
            muestras = grupo.sample(max_count, replace=True, random_state=random_state)
            grupos.append(muestras)
        df_balanced = pd.concat(grupos, ignore_index=True)
        
        print(f"\n✓ Sobremuestreo aplicado: {len(df_balanced)} muestras")
    else:
        df_balanced = df
    
    print("\nDistribución después del balanceo:")
    print(df_balanced['categoria'].value_counts())
    
    return df_balanced


def preprocesar_datos(db_path='database/textos_clasicos.db', 
                     estrategia_balanceo='oversample',
                     test_size=0.2,
                     val_size=0.1,
                     random_state=42):
    """Pipeline completo de preprocesamiento"""
    print("="*60)
    print("PREPROCESAMIENTO DE DATOS")
    print("="*60)
    
    # 1. Cargar datos
    print("\n1. Cargando datos desde base de datos...")
    df = cargar_datos_desde_db(db_path)
    print(f"   ✓ Cargados {len(df)} registros")
    
    # 2. Limpiar textos
    print("\n2. Limpiando y normalizando textos...")
    df['texto_limpio'] = df['texto'].apply(limpiar_texto)
    
    # 3. Normalizar categorías
    print("\n3. Normalizando categorías...")
    df['categoria'] = df['categoria'].apply(normalizar_categorias)
    
    # 4. Filtrar textos cortos
    df = df[df['texto_limpio'].str.len() > 20]
    print(f"   ✓ {len(df)} registros válidos después de filtrado")
    
    # 5. Mostrar categorías encontradas
    categorias_unicas = sorted(df['categoria'].unique())
    print(f"\n4. Categorías encontradas: {categorias_unicas}")
    print(f"   Total de categorías: {len(categorias_unicas)}")
    
    # Mostrar distribución por categoría
    print("\n   Distribución por categoría:")
    for cat in categorias_unicas:
        count = len(df[df['categoria'] == cat])
        print(f"   • {cat}: {count} textos")
    
    # 6. Verificar que tenemos las 3 categorías requeridas
    categorias_requeridas = ['Areté', 'Poder y Política', 'Relación entre Humanos y Dioses']
    categorias_faltantes = [c for c in categorias_requeridas if c not in categorias_unicas]
    
    if categorias_faltantes:
        print(f"\n   ⚠ ADVERTENCIA: Faltan categorías: {categorias_faltantes}")
        print(f"   Categorías disponibles: {categorias_unicas}")
    else:
        print(f"\n   ✓ Todas las 3 categorías requeridas encontradas")
    
    # 7. Balancear clases
    print("\n5. Balanceando clases...")
    df_balanced = balancear_clases(df, estrategia=estrategia_balanceo, random_state=random_state)
    
    # 8. Verificar que después del balanceo siguen las 3 categorías
    categorias_post_balance = sorted(df_balanced['categoria'].unique())
    print(f"\n6. Categorías después del balanceo: {categorias_post_balance}")
    
    if len(categorias_post_balance) < 3:
        print(f"\n   ⚠ ERROR: Se perdieron categorías durante el balanceo!")
        print(f"   Antes: {categorias_unicas}")
        print(f"   Después: {categorias_post_balance}")
        raise ValueError("Se perdieron categorías durante el preprocesamiento")
    
    # 9. Dividir en train/val/test
    print("\n7. Dividiendo en conjuntos de entrenamiento, validación y prueba...")
    
    # Primero separar train+val de test
    train_val_df, test_df = train_test_split(
        df_balanced,
        test_size=test_size,
        stratify=df_balanced['categoria'],
        random_state=random_state
    )
    
    # Luego separar train de val
    val_ratio = val_size / (1 - test_size)
    train_df, val_df = train_test_split(
        train_val_df,
        test_size=val_ratio,
        stratify=train_val_df['categoria'],
        random_state=random_state
    )
    
    print(f"   ✓ Conjunto de entrenamiento: {len(train_df)} muestras")
    print(f"   ✓ Conjunto de validación: {len(val_df)} muestras")
    print(f"   ✓ Conjunto de prueba: {len(test_df)} muestras")
    
    # Verificar distribución en cada conjunto
    print("\n   Distribución en train:")
    print(train_df['categoria'].value_counts())
    print("\n   Distribución en val:")
    print(val_df['categoria'].value_counts())
    print("\n   Distribución en test:")
    print(test_df['categoria'].value_counts())
    
    # 10. Guardar datos preprocesados
    print("\n8. Guardando datos preprocesados...")
    os.makedirs('database', exist_ok=True)
    train_df.to_csv('database/train.csv', index=False)
    val_df.to_csv('database/val.csv', index=False)
    test_df.to_csv('database/test.csv', index=False)
    print("   ✓ Datos guardados en database/")
    
    return train_df, val_df, test_df


def main():
    """Función principal"""
    if not os.path.exists('database/textos_clasicos.db'):
        print("⚠ Error: No se encuentra la base de datos.")
        print("   Ejecute primero: python fix_data_ingestion.py")
        return
    
    train_df, val_df, test_df = preprocesar_datos(
        estrategia_balanceo='oversample',
        random_state=42
    )
    
    print("\n" + "="*60)
    print("✓ PREPROCESAMIENTO COMPLETADO")
    print("="*60)


if __name__ == '__main__':
    main()