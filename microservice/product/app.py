from flask import Flask, request, jsonify
import pika, json
from database import get_connection, crear_tabla

app = Flask(__name__)
crear_tabla()

@app.route('/enviar', methods=['POST'])
def enviar_mensaje():
    data = request.json

    # Guardar en la base de datos
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO productos (nombre, descripcion) VALUES (%s, %s)", (
                data.get("nombre", "Sin nombre"),
                data.get("descripcion", "")
            ))
        conn.commit()

    # Enviar evento a RabbitMQ
    connection = pika.BlockingConnection(pika.ConnectionParameters('rabbitmq'))
    channel = connection.channel()
    channel.queue_declare(queue='cola_eventos')

    channel.basic_publish(
        exchange='',
        routing_key='cola_eventos',
        body=json.dumps({
            "tipo": "producto_creado",
            "mensaje": f"Producto creado: {data.get('nombre')}",
            "data": data
        }).encode()
    )
    connection.close()

    return jsonify({"mensaje": "Producto creado y evento enviado"})
