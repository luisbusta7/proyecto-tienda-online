import uuid

TARJETA_DENEGADA = "4000000000000002"


def procesar_pago(card_number, amount):
    if card_number == TARJETA_DENEGADA:
        return {
            "aprobado": False,
            "transaction_id": "",
            "mensaje": "El banco ha denegado el pago.",
        }

    return {
        "aprobado": True,
        "transaction_id": uuid.uuid4().hex,
        "mensaje": f"Pago de {amount} € aprobado.",
    }