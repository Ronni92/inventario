import pika, json, time

def procesar_evento(ch, method, properties, body):
    evento = json.loads(body.decode())
    print(f"[📊] Reporteador recibió evento: {evento}")
    
    # Aquí podrías hacer estadísticas, enviar a otro servicio, etc.
    # Por ahora solo lo mostramos con un tipo especial
    if evento.get("tipo") == "producto_creado":
        print("[📈] Producto creado detectado en reporteador.")

def consumir_eventos():
    while True:
        try:
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(host='rabbitmq')
            )
            channel = connection.channel()
            channel.queue_declare(queue='cola_eventos')

            channel.basic_consume(queue='cola_eventos', on_message_callback=procesar_evento, auto_ack=True)

            print('[*] Reporteador esperando eventos...')
            channel.start_consuming()
        except Exception as e:
            print(f"[!] Error conectando a RabbitMQ: {e}")
            time.sleep(5)

if __name__ == '__main__':
    consumir_eventos()
