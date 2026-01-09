# Clasificador Semántico de Textos Clásicos mediante LLMs

## Descripción del Proyecto

Sistema de Inteligencia Artificial basado en **Modelos Masivos de Lenguaje (LLMs)** para clasificar fragmentos de textos clásicos en tres categorías temáticas y filosóficas:

1. **Areté** - Virtud y excelencia humana
2. **Poder y Política** - Relaciones de poder y estructuras políticas  
3. **Relación entre Humanos y Dioses** - Interacciones entre lo divino y lo humano

### Características Principales

- Fine-tuning de BERT en español para textos clásicos  
- Pipeline automatizado desde datos crudos hasta modelo desplegado  
- Interfaz gráfica intuitiva para usuarios sin conocimientos técnicos  
- F1-Score de 95.21% (supera ampliamente el criterio de aceptación del 80%)  
- Base de datos SQLite para gestión persistente de datos  

---

## Resultados del Modelo

### Métricas Alcanzadas

| Categoría | Precision | Recall | F1-Score |
|-----------|-----------|--------|----------|
| **Areté** | 100% | 85.71% | 92.31% |
| **Poder y Política** | 100% | 100% | **100%** |
| **Relación Humanos-Dioses** | 87.5% | 100% | 93.33% |

### Métricas Globales

- **Accuracy**: **95.24%**
- **F1-Score Promedio**: **95.21%** (Criterio: ≥80%)
- **Precision Promedio**: 95.83%
- **Recall Promedio**: 95.24%

> **Nota Importante**: El criterio de aceptación establece un F1-Score ≥ 0.8 (80%). Este modelo alcanzó 95.21%, superando el requisito por 15.21 puntos porcentuales.

---

## Estructura del Proyecto

```
ProyectoFinalIA_Completo/
│
├── Dataset/                          # Datos de entrada (7 archivos Excel)
│   ├── 0.xlsx, 1.xlsx, ...
│   └── .gitkeep
│
├── database/                         # Base de datos SQLite
│   ├── textos_clasicos.db           # BD SQLite
│   ├── train.csv                    # Conjunto de entrenamiento
│   ├── val.csv                      # Conjunto de validación
│   └── test.csv                     # Conjunto de prueba
│
├── models/                           # Modelo entrenado
│   ├── clasificador_textos_clasicos/
│   │   ├── model.safetensors        # Modelo BERT (439 MB)
│   │   ├── config.json
│   │   ├── tokenizer.json
│   │   ├── vocab.txt
│   │   └── label_encoder.pkl
│   ├── matriz_confusion.png         # Visualización de resultados
│   └── reporte_clasificacion.csv    # Métricas detalladas
│
├── src/                              # Código fuente
│   ├── __init__.py
│   ├── data_ingestion.py            # Excel → SQLite
│   ├── preprocessing.py             # Limpieza y balanceo
│   ├── model_training.py            # Entrenamiento BERT
│   ├── evaluation.py                # Métricas y evaluación
│   ├── prediction.py                # Módulo de predicción
│   └── gui.py                       # Interfaz gráfica
│
├── train.py                          # Script principal de entrenamiento
├── gui.py                            # Launcher de la GUI
├── setup.py                          # Script de configuración inicial
├── ejemplo_uso.py                    # Ejemplos de uso
├── limpiar_bd.py                     # Limpieza de base de datos
├── verificar_dependencias.py         # Verificación de instalación
├── requirements.txt                  # Dependencias del proyecto
├── .gitignore                        # Configuración de Git
└── README.md                         # Este archivo
```

---

## Instalación y Configuración

### Requisitos Previos

- **Python 3.8+** (recomendado: 3.10 o 3.11)
- **pip** actualizado
- **8GB RAM** mínimo (16GB recomendado)
- **GPU NVIDIA** (opcional, acelera entrenamiento 10-20x)

### Pasos de Instalación

1. **Clonar o descargar el repositorio**

```bash
git clone <URL_del_repositorio>
cd ProyectoFinalIA_Completo
```

2. **Instalar dependencias**

```bash
pip install -r requirements.txt
```

Tiempo estimado: 5-15 minutos (descarga de PyTorch y Transformers)

3. **Verificar instalación**

```bash
python verificar_dependencias.py
```

Este comando verificará:
- Versión de Python
- Estructura de directorios
- Archivos de datos
- Dependencias instaladas
- Hardware disponible (GPU/CPU)

---

## Uso del Sistema

### Opción 1: Usar la Interfaz Gráfica (Recomendado)

El modelo ya está entrenado y listo para usar:

```bash
python gui.py
```

#### Características de la GUI

- **Entrada de texto**: Escribe o pega fragmentos de textos clásicos
- **Cargar desde archivo**: Importa texto desde archivos .txt
- **Clasificación instantánea**: Obtén la categoría predicha
- **Nivel de confianza**: Visualiza el porcentaje de certeza
- **Probabilidades**: Barras de progreso para todas las categorías

### Opción 2: Uso Programático

```python
from src.prediction import ClasificadorTextosClasicos

# Cargar modelo
clasificador = ClasificadorTextosClasicos()

# Clasificar texto
texto = """
La virtud es el camino hacia la excelencia humana. 
Solo mediante la práctica constante de la areté podemos 
alcanzar la plenitud de nuestras capacidades.
"""

categoria, confianza, probabilidades = clasificador.predecir(
    texto, 
    return_probs=True
)

print(f"Categoría: {categoria}")
print(f"Confianza: {confianza*100:.2f}%")

for cat, prob in probabilidades.items():
    print(f"  {cat}: {prob*100:.2f}%")
```

Ver `ejemplo_uso.py` para más ejemplos.

### Opción 3: Re-entrenar el Modelo (Opcional)

Si deseas entrenar el modelo desde cero:

```bash
python train.py
```

**Tiempo estimado**:
- Con GPU: 10-30 minutos
- Con CPU: 1-3 horas

Este script ejecuta automáticamente:
1. Ingesta de datos (Excel → SQLite)
2. Preprocesamiento y balanceo de clases
3. Entrenamiento del modelo BERT
4. Evaluación con métricas completas

---

## Arquitectura Técnica

### Modelo Base

**BERT en Español**: `dccuchile/bert-base-spanish-wwm-uncased`

**Justificación**:
- Pre-entrenado en español (135M parámetros)
- Whole Word Masking para mejor comprensión contextual
- Excelente rendimiento en clasificación de texto
- Estado del arte para textos en español

### Pipeline de Datos

```
Excel Files → SQLite DB → Preprocessing → Train/Val/Test 
→ BERT Fine-tuning → Trained Model → GUI Application
```

### Técnicas Implementadas

#### 1. Gestión de Datos
- Migración Excel → SQLite con SQLAlchemy ORM
- Consultas estructuradas (no lectura directa de archivos)
- Persistencia de datos garantizada

#### 2. Preprocesamiento NLP
- Normalización de texto (minúsculas, caracteres especiales)
- Tokenización con BERT tokenizer
- Balanceo de clases mediante sobremuestreo

#### 3. Transfer Learning
- Fine-tuning sobre BERT pre-entrenado
- Early stopping para prevenir overfitting
- Learning rate scheduling con warmup
- Weight decay para regularización

#### 4. Evaluación
- Matriz de confusión con visualización
- Métricas: Precision, Recall, F1-Score, Accuracy
- Reporte detallado exportado a CSV

### Hiperparámetros Utilizados

```python
model_name = 'dccuchile/bert-base-spanish-wwm-uncased'
max_length = 512          # Longitud máxima de secuencia
batch_size = 16           # Tamaño del batch
learning_rate = 2e-5      # Tasa de aprendizaje
num_epochs = 5            # Número de épocas
weight_decay = 0.01       # Regularización L2
warmup_steps = 100        # Pasos de warmup
```

---

## Evaluación del Modelo

### Matriz de Confusión

![Matriz de Confusión](models/matriz_confusion.png)

**Resultados**:
- **Areté**: 6/7 correctas (85.71%)
- **Poder y Política**: 7/7 correctas (100% - Perfecto)
- **Relación Humanos-Dioses**: 7/7 correctas (100% - Perfecto)

**Total**: 20/21 predicciones correctas = **95.24% de accuracy**

### Interpretación de Resultados

El modelo alcanzó un rendimiento excepcional:

1. F1-Score de 95.21% - Supera el 80% requerido por 15.21 puntos porcentuales
2. Dos categorías con clasificación perfecta (100%)
3. Solo 1 error en 21 predicciones (tasa de error: 4.76%)
4. Balance entre precision y recall en todas las categorías

El único error fue un texto de "Areté" clasificado como "Relación entre Humanos y Dioses", lo cual es comprensible dado que algunos textos clásicos mezclan temas filosóficos con contextos divinos.

---

## Scripts Auxiliares

### Configuración y Diagnóstico

```bash
# Verificar que todo esté configurado correctamente
python setup.py

# Verificar dependencias instaladas
python verificar_dependencias.py

# Limpiar base de datos y empezar de nuevo
python limpiar_bd.py
```

### Ejemplos y Pruebas

```bash
# Probar el clasificador con ejemplos pre-definidos
python ejemplo_uso.py
```

---

## Crear Ejecutable (Opcional)

Para crear un ejecutable standalone que no requiera Python instalado:

### Windows

```bash
pip install pyinstaller
pyinstaller --onefile --windowed gui.py
```

El ejecutable estará en: `dist/gui.exe`

### Distribución

El ejecutable puede distribuirse independientemente, pero requiere:
- Los archivos del modelo en `models/`
- La carpeta `src/` con los módulos

---

## Detalles Técnicos

### Base de Datos SQLite

Estructura de la tabla `textos_clasicos`:

```sql
CREATE TABLE textos_clasicos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    texto TEXT NOT NULL,
    categoria VARCHAR(50) NOT NULL,
    fuente VARCHAR(100)
);
```

### Balanceo de Clases

**Estrategia utilizada**: Sobremuestreo aleatorio (oversample)

**Justificación**:
- Preserva toda la información disponible
- Evita pérdida de datos del submuestreo
- Adecuado para datasets de texto donde la replicación no introduce ruido significativo

**Distribución original**:
- Areté: 35 textos
- Poder y Política: 4 textos
- Relación Humanos-Dioses: 11 textos

**Distribución balanceada**:
- Areté: 35 textos
- Poder y Política: 35 textos
- Relación Humanos-Dioses: 35 textos

---

## Cumplimiento de Especificaciones

### Requisitos Cumplidos

| Especificación | Estado |
|---------------|--------|
| Sistema basado en LLMs | BERT español fine-tuned |
| Clasificación en 3 categorías | Implementado |
| Migración Excel → BD SQL | SQLite con SQLAlchemy |
| Preprocesamiento y balanceo | Oversample + normalización |
| Deep Learning / Transfer Learning | Fine-tuning BERT |
| F1-Score ≥ 0.8 | 95.21% (supera por +15%) |
| Matriz de confusión | Generada y visualizada |
| Métricas completas | Precision, Recall, F1 |
| Interfaz gráfica accesible | GUI con Tkinter |
| Nivel de confianza mostrado | Porcentajes y probabilidades |
| Código documentado | Docstrings completos |
| Repositorio organizado | Estructura modular |

---

## Dependencias del Proyecto

Listado completo en `requirements.txt`:

```
pandas>=2.0.0
openpyxl>=3.1.0
sqlalchemy>=2.0.0
transformers>=4.35.0
torch>=2.1.0
accelerate>=0.26.0
protobuf>=3.20.0
scikit-learn>=1.3.2,<1.5.0
numpy>=1.24.0
matplotlib>=3.7.0
seaborn>=0.12.0
tqdm>=4.66.0
```

---

## Solución de Problemas

### Error: "No se encuentra el modelo"

El modelo ya está entrenado en `models/clasificador_textos_clasicos/`. Si necesitas re-entrenar:

```bash
python train.py
```

### Error: "ModuleNotFoundError"

Asegúrate de instalar todas las dependencias:

```bash
pip install -r requirements.txt
```

### La GUI no se abre

Verifica que tkinter esté instalado:

```bash
python -m tkinter
```

En Linux, puede requerir:

```bash
sudo apt-get install python3-tk
```

### Error de PyTorch (DLL en Windows)

Si encuentras errores de DLL al re-entrenar, instala Visual C++ Redistributable:
- [Descargar desde Microsoft](https://aka.ms/vs/17/release/vc_redist.x64.exe)

**Nota**: El modelo ya está entrenado, por lo que puedes usar la GUI sin necesidad de re-entrenar.

---

## Referencias

### Tecnologías Utilizadas

- **PyTorch** - Framework de Deep Learning
- **Transformers (Hugging Face)** - Modelos pre-entrenados y fine-tuning
- **scikit-learn** - Métricas y preprocesamiento
- **SQLAlchemy** - ORM para base de datos
- **pandas** - Manipulación de datos
- **tkinter** - Interfaz gráfica

### Modelo Pre-entrenado

**dccuchile/bert-base-spanish-wwm-uncased**
- Desarrollado por: Departamento de Ciencias de la Computación, Universidad de Chile
- Entrenado en: Corpus masivo de español
- Licencia: Apache 2.0

### Fundamentos Teóricos

**BERT (Bidirectional Encoder Representations from Transformers)**
- Modelo de lenguaje pre-entrenado bidireccional
- Aprende representaciones contextuales del texto
- Fine-tuning rápido para tareas específicas

**Transfer Learning**
- Aprovecha conocimiento pre-entrenado en español
- Requiere menos datos y tiempo de entrenamiento
- Mejores resultados que entrenar desde cero

---

## Autor

Proyecto desarrollado como trabajo final de Inteligencia Artificial.

---

## Licencia

Este proyecto fue desarrollado con fines académicos.

---

## Checklist de Entrega

### Componentes Completados

- [x] Código fuente completo y organizado
- [x] Modelo entrenado con F1-Score ≥ 0.8 (95.21%)
- [x] GUI funcional y accesible
- [x] Base de datos SQLite implementada
- [x] Matriz de confusión generada
- [x] Reporte de clasificación completo
- [x] Documentación completa (README.md)
- [x] requirements.txt actualizado
- [x] .gitignore configurado
- [ ] Repositorio Git creado
- [ ] Código subido a GitHub/GitLab

### Instrucciones de Entrega

1. Crear repositorio en GitHub/GitLab
2. Subir todo el código del proyecto
3. Entregar enlace del repositorio

---

## Resumen Ejecutivo

Este proyecto implementa un clasificador semántico de textos clásicos usando fine-tuning de BERT en español. El sistema alcanzó un **F1-Score de 95.21%**, superando ampliamente el criterio de aceptación del 80%. 

El modelo logró una clasificación perfecta (100%) en dos de las tres categorías, demostrando la efectividad del Transfer Learning con modelos masivos de lenguaje para tareas específicas de clasificación de texto en dominios especializados como la literatura clásica.

La interfaz gráfica permite a investigadores sin conocimientos técnicos clasificar textos con facilidad, obteniendo no solo la categoría predicha sino también los niveles de confianza y probabilidades para cada clase.

---

**Para comenzar**: 

```bash
# Instalar dependencias
pip install -r requirements.txt

# Ejecutar la GUI
python gui.py
```
