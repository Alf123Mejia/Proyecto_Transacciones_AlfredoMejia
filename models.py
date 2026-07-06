from pydantic import BaseModel, Field

# Defino el molde estricto que deben cumplir todas las transacciones normalizadas
class TransactionItem(BaseModel):
    id: str = Field(..., description="El identificador único de la transacción")
    amount: float = Field(..., description="El monto debe ser estrictamente numérico")
    currency: str = Field(..., description="Código de moneda en formato ISO")
    timestamp: str = Field(..., description="Fecha y hora de la transacción")
    status: str = Field(..., description="Estado unificado: SUCCESS, FAILED o PENDING")
    source: str = Field(..., description="De dónde vino la transacción original")

    class Config:
        # Esto permite que Pydantic maneje errores sin colapsar el programa
        extra = "ignore"