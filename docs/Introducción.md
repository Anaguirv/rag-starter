## ¿Qué es RAG?

**RAG (Retrieval-Augmented Generation)** es una técnica que combina dos mundos:

1. **Recuperación de información (IR)** → buscar fragmentos relevantes en un corpus de documentos.
    
2. **Generación (LLM)** → producir respuestas usando únicamente esos fragmentos.
    

La idea principal es que un modelo de lenguaje no necesita “saberlo todo” en sus parámetros; basta con que recupere la información actualizada de un repositorio controlado y la use como contexto.

**Beneficios clave**:

- Reduce **alucinaciones** del modelo (respuestas inventadas).
    
- Mantiene **conocimiento actualizado** sin reentrenar.
    
- Ofrece **trazabilidad**: siempre cita fuentes con versión y vigencia.
    



## Aplicación en el ejemplo (ISO 45001 en Planta Andina)

El asistente RAG se usa para responder preguntas sobre seguridad (SST), procedimientos y permisos:

- **Problema**: documentos dispersos, versiones contradictorias y mucho tiempo de búsqueda.
    
- **Meta**: que un supervisor o contratista pregunte algo (“¿Qué EPP necesito para LOTO en bomba B-403?”) y reciba en segundos una respuesta correcta, con citas de la versión vigente.
    



## Diseño con POO (Programación Orientada a Objetos)

La presentación propone dividir el sistema en **capas y contratos**:

- **Dominio**
    
    - `Doc`: entidad básica con id, título, texto y metadatos.
        
- **Infraestructura**
    
    - `IVectorStore`: interfaz de buscador (TF-IDF, FAISS, etc.).
        
    - `ApiClient`: gestiona llamadas al LLM (con backoff y timeouts).
        
- **Aplicación**
    
    - `SimpleRAG`: orquesta el flujo recuperar → generar → responder.
        
    - Aplica la política de _“No sé”_ si no hay evidencia suficiente.
        

Este enfoque modular permite **bajo acoplamiento**, fácil **testeo** y escalabilidad.



## Flujo de trabajo en RAG

1. **Indexar** → convertir documentos en vectores/chunks.
    
2. **Recuperar (Retrieve)** → buscar los más relevantes (top-k).
    
3. **Construir Prompt** → inyectar el contexto + reglas (“No sé”, citas).
    
4. **Generar (Generate)** → el LLM responde usando **solo** el contexto.
    



# 🛠️ Manual para realizar la actividad (Laboratorio RAG)

A continuación, los pasos que un estudiante debe seguir para implementar el laboratorio:

### 1. Preparar el entorno

`python -m venv venv # Activar entorno virtual # Windows: .\venv\Scripts\activate # macOS/Linux: source venv/bin/activate  # Instalar dependencias pip install "scikit-learn>=1.3,<2.0" numpy requests python-dotenv`

Crear un archivo **`.env`** con las claves de API:

`API_URL=https://api.openai.com/v1/responses API_KEY=sk-...`



### 2. Estructurar el proyecto

Organiza las carpetas así:

`/src   domain.py         # Clase Doc   tfidf_store.py    # Implementación de IVectorStore con TF-IDF   api_client.py     # Cliente HTTP para LLM   rag_service.py    # Orquestador SimpleRAG   main.py           # Script de prueba /artefacts          # Logs y salidas requirements.txt .env.example README.md`



### 3. Implementar los módulos principales

- **domain.py** → clase `Doc`.
    
- **tfidf_store.py** → clase `TfidfStore` para indexar y buscar.
    
- **api_client.py** → clase `ApiClient` con reintentos y timeouts.
    
- **rag_service.py** → clase `SimpleRAG` que coordina retrieve → prompt → generate.
    
- **main.py** → script que carga documentos de ejemplo, indexa y prueba preguntas.
    



### 4. Cargar documentos de prueba

- Usar entre **8–12 documentos**.
    
- Aplicar **chunking** (dividir en fragmentos de 300–800 tokens).
    
- Añadir **metadatos** (área, proceso, versión, vigencia, dueño).
    

Ejemplo en `main.py`:

`docs = [   Doc("d1", "Norma laboratorio", "Use gafas y guantes. No comer en el laboratorio."),   Doc("d2", "RAG en una oración", "RAG combina recuperación de documentos con un modelo generativo."),   Doc("d3", "Métrica F1", "F1 es la media armónica entre precisión y recall."), ]`



### 5. Hacer consultas y evaluar

- Probar **5 preguntas reales**.
    
- Ajustar parámetros:
    
    - `k=4` (número de fragmentos recuperados).
        
    - `threshold=0.12` (umbral mínimo de similitud).
        

Ejemplo:

`res = rag.answer("¿Qué es RAG y por qué se usa?") print("Respuesta:\n", res['answer']) print("Fuentes:", res['sources'])`



### 6. Medir resultados

- Registrar: latencia (ms), `k`, threshold, documentos recuperados.
    
- Evaluar:
    
    - % de respuestas con citas válidas.
        
    - % de “No sé” razonables.
        
    - Costos en tokens.
        



### 7. Buenas prácticas

- Limpiar texto y eliminar duplicados.
    
- Ordenar fragmentos por relevancia antes de truncar.
    
- Implementar política clara de “No sé”.
    
- Usar caché si las consultas son repetitivas.


### Cómo correrlo (rápido)

1. Crear y activar venv; instalar deps:
```py
python -m venv venv 

# Windows: .\venv\Scripts\activate 
# macOS/Linux: source venv/bin/activate 

pip install -r requirements.txt`

```

2. Copiar `.env.example` a `.env` y completar `API_KEY`. (Usa `API_URL` por defecto).
    
    Presentación_RAG
    
3. Ejecutar la demo:
    

`python -m src.main`