Agente Ia

Este proyecto consiste en un agente de Inteligencia Artificial conversacional basado en la arquitectura en el cual hay que colocar un api key en el apartado GROQ_API_KEY = "tu_api_key_de_groq_aqui" para que el programa funcione.

##

El bot actúa como un consultor virtual para el gimnasio **Titan Fitness Club**. Su función principal es responder dudas de los usuarios sobre membresías, servicios, horarios, precios y reglamentos internos basándose **únicamente** en el archivo `manual_gym_titan_10paginas.pdf`.

**Características principales:**
* **Conocimiento acotado:** Responde estrictamente con la información extraída del PDF.
* **Control de contexto:** Rechaza de forma amable cualquier pregunta ajena al ámbito del gimnasio.
* **Métricas en tiempo real:** Registra el consumo de tokens (Entrada, Salida y Totales) y calcula el costo monetario estimado en USD por consulta.

  


##  Bibliotecas Utilizadas

Para ejecutar esta aplicación se utilizan las siguientes bibliotecas de Python:

* **`streamlit`**: Para la creación de la interfaz gráfica web e interactiva del chat.
* **`groq`**: Cliente oficial para conectar con la API de modelos de lenguaje (LLM).
* **`pdfplumber`**: Para la lectura y extracción precisa del texto contenido en el archivo PDF


  
