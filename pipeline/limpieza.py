"""Reglas de limpieza (Python puro, sin Beam)."""
import csv
import json
import datetime as dt

TIENDAS = {f"S{i:03d}" for i in range(1, 11)}
PRODUCTOS = {f"P{i:03d}" for i in range(1, 25)}
PAGOS = {"efectivo": "efectivo", "nequi": "nequi", "daviplata": "daviplata",
         "pse": "pse", "contra_entrega": "contra_entrega",
         "tc": "tarjeta_credito", "tarjeta_credito": "tarjeta_credito",
         "tarjeta_crédito": "tarjeta_credito",
         "td": "tarjeta_debito", "tarjeta_debito": "tarjeta_debito",
         "tarjeta_débito": "tarjeta_debito"}


def medio_pago(texto):
    clave = str(texto or "").strip().lower().replace(" ", "_")
    return PAGOS.get(clave, "otro")


def leer_fecha(texto):
    t = str(texto or "").strip()
    try:
        if "/" in t:
            d = dt.datetime.strptime(t, "%d/%m/%Y %H:%M")
        else:
            d = dt.datetime.fromisoformat(t)
    except ValueError:
        return None
    return d if 2020 <= d.year <= 2030 else None


def limpiar_venta(linea):
    """Devuelve (fila, None) si es valida o (None, motivo) si se descarta."""
    c = next(csv.reader([linea]))
    if len(c) != 13:
        return None, "columnas_incorrectas"
    ticket, tienda, _, _, fecha, producto, _, _, unid, precio, total, pago, _ = c
    tienda = tienda.strip().upper()
    producto = producto.strip().upper()
    if tienda not in TIENDAS:
        return None, "tienda_invalida"
    if producto not in PRODUCTOS:
        return None, "producto_inexistente"
    try:
        unid = int(unid)
    except ValueError:
        return None, "unidades_invalidas"
    if unid <= 0:
        return None, "unidades_no_positivas"
    try:
        precio, total = float(precio), float(total)
    except ValueError:
        return None, "monto_no_numerico"
    if not abs(total - unid * precio) <= 0.5:
        return None, "monto_inconsistente"
    d = leer_fecha(fecha)
    if d is None:
        return None, "fecha_invalida"
    return {
        "fecha": d.date().isoformat(),
        "fecha_hora": d.isoformat() + ("" if d.tzinfo else "-05:00"),
        "documento_id": ticket.strip(), "canal": "tienda_fisica",
        "tienda_id": tienda, "producto_id": producto, "unidades": unid,
        "precio_unitario": round(precio), "monto": round(total),
        "medio_pago": medio_pago(pago), "cliente_id": None,
        "estado": "completada",
    }, None

def limpiar_orden(linea):
    """Devuelve ((filas_venta, orden), None) o (None, motivo)."""
    try:
        o = json.loads(linea)
    except ValueError:
        return None, "json_ilegible"
    tienda = (o.get("fulfillment_store") or {}).get("store_id", "")
    tienda = str(tienda).strip().upper()
    if tienda not in TIENDAS:
        return None, "tienda_invalida"
    items = o.get("items")
    if not items:
        return None, "sin_items"
    d = leer_fecha(o.get("order_datetime"))
    if d is None:
        return None, "fecha_invalida"
    cliente = o.get("customer") or {}
    comun = {
        "fecha": d.date().isoformat(),
        "fecha_hora": d.isoformat() + ("" if d.tzinfo else "-05:00"),
        "canal": str(o.get("channel", "")).strip().lower(),
        "tienda_id": tienda, "cliente_id": cliente.get("customer_id"),
        "medio_pago": medio_pago((o.get("payment") or {}).get("method")),
        "estado": str(o.get("order_status", "")).strip().lower(),
    }
    orden_id = str(o.get("order_id", "")).strip()
    filas = []
    for item in items:
        producto = str(item.get("product_id", "")).strip().upper()
        if producto not in PRODUCTOS:
            return None, "producto_inexistente"
        try:
            unid = int(item.get("quantity"))
            precio = float(item.get("unit_price"))
        except (TypeError, ValueError):
            return None, "item_no_numerico"
        if unid <= 0:
            return None, "cantidad_no_positiva"
        filas.append({**comun, "documento_id": orden_id,
                      "producto_id": producto, "unidades": unid,
                      "precio_unitario": round(precio),
                      "monto": round(unid * precio)})
    subtotal = sum(f["monto"] for f in filas)
    domicilio = o.get("delivery_fee")
    if domicilio is None:
        domicilio = 0 if subtotal >= 100000 else 6900
    domicilio = int(domicilio)
    orden = {**comun, "orden_id": orden_id, "segmento": cliente.get("segment"),
             "lineas": len(filas), "subtotal": subtotal,
             "domicilio": domicilio, "total": subtotal + domicilio}
    return (filas, orden), None


def entero(valor):
    try:
        return int(valor)
    except (TypeError, ValueError):
        return None


def limpiar_inventario(linea):
    """Devuelve (fila, None) o (None, motivo)."""
    try:
        e = json.loads(linea)
    except ValueError:
        return None, "json_ilegible"
    tienda = str(e.get("store_id", "")).strip().upper()
    producto = str(e.get("product_id", "")).strip().upper()
    if producto not in PRODUCTOS:
        return None, "producto_inexistente"
    if tienda not in TIENDAS:
        return None, "tienda_invalida"
    stock = entero(e.get("stock_after"))
    if stock is None:
        return None, "stock_nulo"
    if stock < 0:
        return None, "stock_negativo"
    d = leer_fecha(e.get("event_date"))
    if d is None:
        return None, "fecha_invalida"
    return {
        "evento_id": e.get("event_id"), "evento": e.get("event_type"),
        "fecha": d.date().isoformat(), "tienda_id": tienda,
        "producto_id": producto, "cantidad": entero(e.get("quantity")),
        "stock": stock, "vendido_7d": entero(e.get("units_sold_7d")),
        "punto_reorden": entero(e.get("reorder_point")),
        "zona": e.get("warehouse_zone"), "proveedor_id": e.get("supplier_id"),
    }, None