from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
import pika, json, threading, time

app = Flask(__name__)

# Configuración PostgreSQL
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://eventos_user:eventos_pass@db_eventos:5432/eventos_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Evento(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tipo = db.Column(db.String(50))
    mensaje = db.Column(db.Text)

# Endpoint para ver todos los eventos
@app.route('/eventos', methods=['GET'])
def obtener_eventos():
    eventos = Evento.query.all()
    resultado = []
    for e in eventos:
        resultado.append({
            "id": e.id,
            "tipo": e.tipo,
            "mensaje": json.loads(e.mensaje)
        })
    return jsonify(resultado)

def consumir_eventos():
    while True:
        try:
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(host='rabbitmq')
            )
            channel = connection.channel()
            channel.queue_declare(queue='cola_eventos')

            def callback(ch, method, properties, body):
                print(f" [x] Evento recibido: {body.decode()}")
                data = json.loads(body.decode())

                nuevo_evento = Evento(
                    tipo=data.get("tipo", "desconocido"),
                    mensaje=json.dumps(data)
                )
                db.session.add(nuevo_evento)
                db.session.commit()

            channel.basic_consume(queue='cola_eventos', on_message_callback=callback, auto_ack=True)
            print(' [*] Esperando eventos...')
            channel.start_consuming()
        except Exception as e:
            print(f"[!] Error conectando a RabbitMQ o DB: {e}")
            time.sleep(5)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    
    # Ejecutar el consumidor en segundo plano
    threading.Thread(target=consumir_eventos, daemon=True).start()

    # Ejecutar servidor Flask
    app.run(host='0.0.0.0', port=5001)
