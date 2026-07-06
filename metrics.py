# Recibo la lista de transacciones válidas y el número de las que fallaron
def calculate_metrics(valid_transactions, invalid_count):
    metrics = {
        "total_processed": len(valid_transactions) + invalid_count,
        "valid_count": len(valid_transactions),
        "invalid_count": invalid_count,
        "by_status": {},
        "by_currency": {}
    }

    for tx in valid_transactions:
        # Cuento cuántas hay de cada estado (SUCCESS, FAILED, PENDING)
        metrics["by_status"][tx.status] = metrics["by_status"].get(tx.status, 0) + 1
        
        # Sumo el dinero agrupado por el tipo de moneda
        if tx.currency not in metrics["by_currency"]:
            metrics["by_currency"][tx.currency] = 0.0
        metrics["by_currency"][tx.currency] += tx.amount

    return metrics