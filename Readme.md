# Nota Técnica: Normalización de Transacciones Multifuente

**Autor:** Alfredo Javier Mejía Cardoza

## 1. Decisiones de Diseño y Arquitectura
Para este proyecto, decidí implementar una arquitectura modular separando la lógica en distintos archivos (configuración, validación, transformación y presentación). 

El esquema final de datos fue definido para asegurar consistencia absoluta:
- `id`: Cadena de texto única.
- `amount`: Valor numérico (flotante) estricto.
- `currency`: Código ISO 4217 (ej. USD, EUR).
- `timestamp`: Formato de fecha y hora ISO-8601.
- `status`: Normalizado a SUCCESS, FAILED o PENDING.
- `source`: Origen del registro.

Aprovechando mi perfil orientado al frontend y la experiencia multimedia, decidí no limitarme a una simple salida por consola. Implementé una interfaz visual interactiva utilizando `Streamlit` y `Plotly` para exponer las métricas y permitir la exploración mediante filtros dinámicos y gráficos en tiempo real.

## 2. Reglas de Validación y Descarte
- **Rechazo Total:** Cualquier registro sin identificador (`id`) o cuyo monto (`amount`) no pueda convertirse matemáticamente a un número, es descartado por completo.
- **Cuarentena:** Los registros con estados irreconocibles (que no hacen match con `config.json`) o formatos corruptos se almacenan en una lista de cuarentena para poder ser auditados posteriormente, evitando que contaminen la lista de los válidos.
- **Tipado Estricto:** Utilicé la librería `Pydantic` como barrera de seguridad en mi archivo de modelos para garantizar que la estructura final coincida exactamente con mi esquema.

## 3. Uso Consciente de IA
La Inteligencia Artificial fue utilizada estrictamente como un "par técnico" y asistente de desarrollo para agilizar la escritura de la interfaz gráfica y estructurar el esqueleto básico de Python. 

**Aclaración importante:** El esquema final de datos, las reglas de normalización de las transacciones y los criterios absolutos de validez o descarte fueron definidos 100% por mí. Se le instruyó explícitamente a la IA que implementara mi lógica de negocio, ajustando sus sugerencias para que cumplieran estrictamente con mi arquitectura y los requisitos de la rúbrica.