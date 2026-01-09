

import pandas as pd
import os
from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from tqdm import tqdm
import re

Base = declarative_base()


class TextoClasico(Base):
    """Modelo de tabla para almacenar textos clásicos"""
    __tablename__ = 'textos_clasicos'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    texto = Column(Text, nullable=False)
    categoria = Column(String(50), nullable=False)
    fuente = Column(String(100))


def crear_base_datos(db_path='database/textos_clasicos.db'):
    """Crea la base de datos y las tablas"""
    engine = create_engine(f'sqlite:///{db_path}', echo=False)
    Base.metadata.create_all(engine)
    return engine


def detectar_categoria_desde_fila(df):
    """
    Detecta la categoría desde la primera fila que contiene 'Etiqueta'
    """
    for idx, row in df.iterrows():
        for col in df.columns:
            valor = str(row[col]).lower().strip()
            if 'etiqueta' in valor:
                # La categoría está en este valor
                if 'areté' in valor or 'arete' in valor:
                    return 'Areté'
                elif 'poder' in valor or 'política' in valor or 'politica' in valor:
                    return 'Poder y Política'
                elif 'dios' in valor or 'humano' in valor or 'relación' in valor or 'relacion' in valor:
                    return 'Relación entre Humanos y Dioses'
    return None


def procesar_archivo_formato_1(df, archivo):
    """
    Procesa archivos con formato: Etiqueta en fila 0, datos en columna 2
    Archivos: 0.xlsx, 1.xlsx, 2.xlsx, 3.xlsx
    """
    datos = []
    
    # Detectar categoría desde primera fila
    categoria = detectar_categoria_desde_fila(df)
    
    if not categoria:
        print(f"  ⚠ No se detectó categoría en {archivo}")
        return datos
    
    print(f"  ✓ Categoría detectada: {categoria}")
    
    # Buscar columna de texto (la más larga)
    texto_col = None
    for col in df.columns:
        if df[col].dtype == 'object':
            try:
                avg_len = df[col].astype(str).str.len().mean()
                if avg_len > 50:  # Textos largos
                    texto_col = col
                    break
            except:
                pass
    
    if not texto_col:
        print(f"  ⚠ No se encontró columna de texto en {archivo}")
        return datos
    
    # Procesar cada fila (saltando headers)
    for idx, row in df.iterrows():
        if idx < 3:  # Saltar primeras 3 filas (headers)
            continue
        
        texto = str(row[texto_col]).strip()
        
        # Validar texto
        if texto and texto != 'nan' and len(texto) > 20:
            # Filtrar valores no deseados
            if not any(bad in texto.lower() for bad in ['número', 'canto', 'versos', 'etiqueta', 'cita']):
                datos.append({
                    'texto': texto,
                    'categoria': categoria,
                    'fuente': archivo
                })
    
    return datos


def procesar_archivo_formato_2(df, archivo):
    """
    Procesa archivos con formato: Categorías en columnas separadas
    Archivo: 4.xlsx
    """
    datos = []
    
    # Definir las columnas que contienen categorías y sus textos
    categorias_columnas = {
        'Areté': (2, 6),  # Col 2 = categoría, Col 6 = texto
        'Política y Poder': (9, 13),  # Col 9 = categoría, Col 13 = texto
        'Relación entre Humanos y Dioses': (16, 20)  # Col 16 = categoría, Col 20 = texto
    }
    
    # Mapear nombres de columnas
    columnas = list(df.columns)
    
    for categoria_nombre, (cat_idx, texto_idx) in categorias_columnas.items():
        if texto_idx < len(columnas):
            texto_col = columnas[texto_idx]
            
            # Procesar cada fila
            for idx, row in df.iterrows():
                if idx < 3:  # Saltar headers
                    continue
                
                texto = str(row[texto_col]).strip()
                
                # Validar texto
                if texto and texto != 'nan' and len(texto) > 20:
                    if not any(bad in texto.lower() for bad in ['número', 'canto', 'versos', 'n°', 'cita']):
                        datos.append({
                            'texto': texto,
                            'categoria': categoria_nombre,
                            'fuente': archivo
                        })
    
    return datos


def procesar_archivo_formato_3(df, archivo):
    """
    Procesa archivos con formato: Etiqueta en primera columna de texto
    Archivo: 5.xlsx
    """
    datos = []
    
    # La categoría está en la columna que tiene nombre largo
    categoria_col = None
    texto_col = None
    
    for col in df.columns:
        if 'Ilíada' in col or 'Editorial' in col:
            categoria_col = col
            texto_col = col
            break
    
    if not categoria_col:
        return datos
    
    # Buscar la categoría en las primeras filas
    categoria = None
    for idx, row in df.iterrows():
        valor = str(row[categoria_col]).lower().strip()
        if 'etiqueta' in valor:
            if 'areté' in valor or 'arete' in valor:
                categoria = 'Areté'
                break
    
    if not categoria:
        return datos
    
    print(f"  ✓ Categoría detectada: {categoria}")
    
    # Procesar textos
    for idx, row in df.iterrows():
        if idx < 2:  # Saltar headers
            continue
        
        texto = str(row[texto_col]).strip()
        
        if texto and texto != 'nan' and len(texto) > 20:
            if not any(bad in texto.lower() for bad in ['número', 'canto', 'versos', 'etiqueta', 'cita']):
                datos.append({
                    'texto': texto,
                    'categoria': categoria,
                    'fuente': archivo
                })
    
    return datos


def procesar_archivo_formato_4(df, archivo):
    """
    Procesa archivos con formato: Sin etiqueta clara (solo dioses)
    Archivo: 6.xlsx
    """
    datos = []
    
    # Este archivo tiene textos sobre dioses sin etiqueta
    categoria = 'Relación entre Humanos y Dioses'
    
    # Buscar columna de texto
    texto_col = None
    for col in df.columns:
        if df[col].dtype == 'object':
            try:
                avg_len = df[col].astype(str).str.len().mean()
                if avg_len > 50:
                    texto_col = col
                    break
            except:
                pass
    
    if not texto_col:
        return datos
    
    print(f"  ✓ Categoría asignada: {categoria}")
    
    # Procesar textos
    for idx, row in df.iterrows():
        if idx < 1:  # Saltar header
            continue
        
        texto = str(row[texto_col]).strip()
        
        if texto and texto != 'nan' and len(texto) > 20:
            if not any(bad in texto.lower() for bad in ['número', 'canto', 'versos', 'cita']):
                datos.append({
                    'texto': texto,
                    'categoria': categoria,
                    'fuente': archivo
                })
    
    return datos


def leer_archivos_excel(dataset_dir='Dataset'):
    """Lee todos los archivos Excel del directorio Dataset"""
    datos = []
    
    archivos = sorted([f for f in os.listdir(dataset_dir) if f.endswith('.xlsx')])
    
    print(f"Encontrados {len(archivos)} archivos Excel\n")
    
    for archivo in tqdm(archivos, desc="Procesando archivos"):
        try:
            file_path = os.path.join(dataset_dir, archivo)
            df = pd.read_excel(file_path)
            
            print(f"\n📄 Procesando: {archivo}")
            
            # Determinar formato y procesar
            if archivo in ['0.xlsx', '1.xlsx', '2.xlsx', '3.xlsx']:
                datos_archivo = procesar_archivo_formato_1(df, archivo)
            elif archivo == '4.xlsx':
                datos_archivo = procesar_archivo_formato_2(df, archivo)
            elif archivo == '5.xlsx':
                datos_archivo = procesar_archivo_formato_3(df, archivo)
            elif archivo == '6.xlsx':
                datos_archivo = procesar_archivo_formato_4(df, archivo)
            else:
                print(f"  ⚠ Formato desconocido, intentando detección automática...")
                datos_archivo = procesar_archivo_formato_1(df, archivo)
            
            print(f"  ✓ Extraídos {len(datos_archivo)} textos")
            datos.extend(datos_archivo)
            
        except Exception as e:
            print(f"  ✗ Error procesando {archivo}: {e}")
            continue
    
    return datos


def migrar_a_base_datos(datos, engine):
    """Migra los datos a la base de datos"""
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        # Limpiar tabla existente
        session.query(TextoClasico).delete()
        
        # Insertar nuevos datos
        for dato in tqdm(datos, desc="Insertando en BD"):
            registro = TextoClasico(
                texto=dato['texto'],
                categoria=dato['categoria'],
                fuente=dato['fuente']
            )
            session.add(registro)
        
        session.commit()
        print(f"\n✓ Migrados {len(datos)} registros a la base de datos")
        
        # Mostrar estadísticas
        print("\n" + "="*60)
        print("ESTADÍSTICAS POR CATEGORÍA")
        print("="*60)
        
        categorias = session.query(TextoClasico.categoria).distinct().all()
        
        for cat in categorias:
            count = session.query(TextoClasico).filter_by(categoria=cat[0]).count()
            print(f"  • {cat[0]:<40} {count:>3} textos")
        
        print("="*60)
            
    except Exception as e:
        session.rollback()
        print(f"✗ Error en la migración: {e}")
        raise
    finally:
        session.close()


def main():
    """Función principal de ingesta"""
    print("="*60)
    print("INGESTA DE DATOS CORREGIDA")
    print("="*60)
    
    # Crear directorio de base de datos si no existe
    os.makedirs('database', exist_ok=True)
    
    # Crear base de datos
    engine = crear_base_datos()
    
    # Leer archivos Excel
    datos = leer_archivos_excel()
    
    if not datos:
        print("\n⚠ No se encontraron datos para migrar")
        return
    
    print(f"\n✓ Total de registros válidos: {len(datos)}")
    
    # Mostrar distribución antes de guardar
    print("\nDistribución de textos por categoría:")
    from collections import Counter
    distribucion = Counter([d['categoria'] for d in datos])
    for cat, count in distribucion.items():
        print(f"  • {cat}: {count} textos")
    
    # Migrar a base de datos
    migrar_a_base_datos(datos, engine)
    
    print("\n✓ Ingesta completada exitosamente")


if __name__ == '__main__':
    main()