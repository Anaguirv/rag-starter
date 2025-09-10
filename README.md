
# 🧠 RAG con POO — Starter

Este proyecto es un **starter kit** para implementar un **sistema RAG (Retrieval-Augmented Generation)** con **Programación Orientada a Objetos (POO)** en Python.

Incluye:
- Definición de entidades y contratos (`Doc`, `IVectorStore`, `IRAGService`).
- Un **retriever local** basado en TF-IDF.
- Un **cliente API** con reintentos y fallback entre `/responses` y `/chat/completions`.
- Un **orquestador `SimpleRAG`** que construye prompts con citas y maneja la política de *“No sé”*.
- Ejemplo mínimo en `main.py`.



## 🚀 Inicio Rápido

### 1. Clonar o descomprimir
```bash
# Si lo descargaste como ZIP
cd rag_poo_starter
```

### 2. Crear entorno virtual
```bash
python -m venv venv
# Windows
.\venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 3. Instalar dependencias
```
pip install -r requirements.txt
```

### 4. Configurar variables de entorno
Copia el archivo .env.example a .env y edítalo con tu clave de OpenAI:
```
# En Windows PowerShell
Copy-Item .env.example .env

# En macOS/Linux
cp .env.example .env
```

Edita .env y coloca tu clave:
```
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx
MODEL=gpt-4o-mini
```

### 5. Ejecutar la demo
```
python -m src.main
```

Deberías ver en consola algo como:
```
Respuesta:
 RAG combina recuperación de documentos con un modelo generativo. [2]
Fuentes: [{'id': 'd2', 'title': 'RAG en una oración', 'score': 0.17}, ...]
```

## 📂 Estructura del proyecto
```bash
rag_poo_starter/
├── src/
│   ├── domain.py        # Entidades y contratos
│   ├── tfidf_store.py   # Implementación del retriever (TF-IDF)
│   ├── api_client.py    # Cliente HTTP con backoff y fallback
│   ├── rag_service.py   # Orquestador SimpleRAG
│   └── main.py          # Demo de uso
├── artefacts/           # Logs y métricas en formato JSONL
├── .env.example         # Ejemplo de configuración
├── requirements.txt     # Dependencias
└── README.md            # Este archivo
```

## 🛠️ Personalización

- Documentos de ejemplo → Se encuentran en main.py. Puedes reemplazarlos por tus propios textos (Doc) con id, title y text.

- Parámetros del RAG →

- k=4 (cantidad de fragmentos recuperados).

- threshold=0.12 (umbral de similitud mínima).

- Logs → Cada consulta se registra en artefacts/logs.jsonl con tiempo de respuesta, fuentes y preview.

## ❓ Solución de problemas

- 401 Unauthorized
  - Asegúrate de usar una clave válida de OpenAI.
  - Edita .env con OPENAI_API_KEY=sk-... y reactiva el venv.

- Respuesta “No sé” constante
  - Revisa tus documentos: deben contener suficiente contexto.
  - Ajusta k y threshold en la llamada rag.answer(...).
  - Mejora el prompt en rag_service.py para ser menos estricto.

## Script de prueba API KEY
```bash
# Estar en la raíz del proyecto donde está .env y test_openai.py
.\venv\Scripts\activate
python .\test_openai.py
```
Resultado esperado:
- Si todo está OK, verás ✔ Éxito en alguno de los dos endpoints y un extracto de la respuesta “OK…”.

- Si aparece 401, el script muestra el cuerpo del error y recomendaciones (clave inválida, variable incorrecta, etc.).
