from .domain import Doc
from .tfidf_store import TfidfStore
from .rag_service import SimpleRAG

def demo():
    docs = [
        Doc('d1','Norma laboratorio','Use gafas y guantes. No comer en el laboratorio.'),
        Doc('d2','RAG en una oración','RAG combina recuperación de documentos con un modelo generativo.'),
        Doc('d3','Métrica F1','F1 es la media armónica entre precisión y recall.'),
        Doc('d4','Política de citas','Citar las fuentes como [n] y ser transparente sobre vacíos.'),
    ]
    store = TfidfStore(); store.index(docs)
    rag = SimpleRAG(store)
    res = rag.answer('¿Qué es RAG y por qué se usa?')
    print('Respuesta:\n', res['answer'])
    print('Fuentes:', res['sources'])

if __name__ == '__main__':
    try:
        demo()
    except RuntimeError as e:
        print('\n[ERROR] ', e)
        print('> Revisa tu .env: define API_KEY o OPENAI_API_KEY, y asegúrate de activar el venv.')
    except Exception as e:
        print('\n[ERROR no controlado] ', repr(e))
        print('> Si ves 401, prueba con OPENAI_API_KEY. También puedes borrar API_URL para usar el default.')
