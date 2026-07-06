import json
import re
from datetime import datetime
from models import TransactionItem

# Cargo las reglas de mapeo que definí en el config.json
def load_config():
    with open("config.json", "r", encoding="utf-8") as file:
        return json.load(file)

config_data = load_config()

def normalize_status(raw_status):
    # Busco a qué estado estandarizado pertenece el valor original
    if not raw_status:
        return "UNKNOWN"
        
    raw_status_lower = str(raw_status).lower()
    for standard_status, variations in config_data["status_mapping"].items():
        if raw_status_lower in [v.lower() for v in variations]:
            return standard_status
            
    return "UNKNOWN" # Si no lo reconozco, se va a cuarentena

def clean_amount(raw_amount):
    # Limpio el monto de símbolos como € o $ y lo convierto a número decimal
    if raw_amount is None:
        return None
    if isinstance(raw_amount, (int, float)):
        return float(raw_amount)
        
    clean_str = re.sub(r'[^\d.,]', '', str(raw_amount)).replace(',', '.')
    try:
        return float(clean_str)
    except ValueError:
        return None

def process_transaction(raw_tx, source_name="archivo_local"):
    # Extraigo los datos sin importar la estructura original de donde vengan
    tx_id = raw_tx.get("id") or raw_tx.get("transaction_id") or raw_tx.get("ref")
    raw_amount = raw_tx.get("amount") or raw_tx.get("total")
    
    # Regla de descarte absoluta: si no trae ID o monto, va para afuera
    if not tx_id or raw_amount is None:
        return None, "Descartada: Falta ID o monto principal"
        
    amount = clean_amount(raw_amount)
    if amount is None:
        return None, "Descartada: Monto no es numérico"

    # Manejo de la moneda (si trae símbolo de euro, asumo EUR, sino busco el campo)
    currency = raw_tx.get("currency") or raw_tx.get("currency_code")
    if not currency:
        if '€' in str(raw_amount):
            currency = "EUR"
        else:
            currency = "USD"
            
    # Extraigo la fecha
    timestamp = raw_tx.get("timestamp") or raw_tx.get("created_at") or raw_tx.get("date") or str(datetime.now())
    
    # Extraigo y normalizo el estado
    raw_status = raw_tx.get("status") or raw_tx.get("state") or raw_tx.get("result")
    status = normalize_status(raw_status)

    if status == "UNKNOWN":
        return None, "Cuarentena: Estado no reconocido por el sistema"

    # Empaqueto los datos limpios y los paso por mi validador estricto de Pydantic
    try:
        clean_item = TransactionItem(
            id=str(tx_id),
            amount=amount,
            currency=str(currency).upper(),
            timestamp=str(timestamp),
            status=status,
            source=source_name
        )
        return clean_item, "Válida"
    except Exception as e:
        return None, f"Cuarentena: Error de formato ({str(e)})"