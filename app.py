from typing import Any, Literal
import pyttsx3
import speech_recognition
import pywhatkit
import yfinance
import pyjokes
import webbrowser
import datetime
import wikipedia

MSJ_RESPUESTA = 'Sigo esperando'

# Escuchar nuestro microfono y debolver el audio
def transformar_audio_texto() -> Any | Literal['']:
    r = speech_recognition.Recognizer()

    with speech_recognition.Microphone() as origen:
        r.pause_threshold = 0.8
        print('ya puedes hablar')

        audio = r.listen(origen)

        try:
            pedido = r.recognize_google(audio, language='es-mx')
            print(f'Dijiste: {pedido}')
            return pedido
        except speech_recognition.UnknownValueError:
            print('ups, no entendi')
            return MSJ_RESPUESTA
        except speech_recognition.RequestError:
            print('ups, no hay servicio')
            return MSJ_RESPUESTA

# Funcion para que el asistente pueda ser escuchado
def hablar(mensaje) -> None:
    motor = pyttsx3.init(driverName='nsss')
    motor.setProperty('voice', 'com.apple.eloquence.es-MX.Reed')
    motor.say(mensaje)
    motor.runAndWait()

def pedir_dia() -> None:
    dia = datetime.date.today()
    dia_semana = dia.weekday()

    calendario = {
        0: 'Lunes',
        1: 'Martes',
        2: 'Miércoles',
        3: 'Jueves',
        4: 'Viernes',
        5: 'Sábado',
        6: 'Domingo',
    }

    hablar(f'Hoy es {calendario[dia_semana]}')

def pedir_hora() -> None:
    hora = datetime.datetime.now()
    hora = f'En este momento son las {hora.hour} horas con {hora.minute} minutos y {hora.second} segundos.'
    hablar(hora)

def saludo_inicial() -> None:
    hora = datetime.datetime.now()

    if hora.hour < 6 or hora.hour > 20:
        momento = 'Buenas noches'
    elif hora.hour >= 6 and hora.hour < 13:
        momento = 'Buen día'
    else:
        momento = 'Buenas tardes'

    hablar(f'{momento}, soy tu asistente virtual. Por favor dime en que te puedo ayudar.')

def centro_pedidos() -> None:
    saludo_inicial()

    comenzar = True
    while comenzar:
        pedido = transformar_audio_texto().lower()

        if 'abrir youtube' in pedido:
            hablar('Con gusto, estoy abriendo youtube')
            webbrowser.open('https://www.youtube.com')
        elif 'abrir navegador' in pedido:
            hablar('Abriendo navegador')
            webbrowser.open('https://www.google.com')
        elif 'qué día es hoy' in pedido:
            pedir_dia()
        elif 'qué hora es' in pedido:
            pedir_hora()
        elif 'buscar en wikipedia' in pedido:
            hablar('Buscando eso en wikipedia')
            pedido = pedido.replace('buscar en wikipedia', '')
            wikipedia.set_lang('es')
            resultado = wikipedia.summary(pedido, sentences=1)
            hablar('Wikipedia dice lo siguiente')
            hablar(resultado)
        elif 'busca en internet' in pedido:
            hablar('Trabajo en ello')
            pedido = pedido.replace('busca en internet', '')
            pywhatkit.search(pedido)
            hablar('Esto es lo que eh encontrado')
        elif 'reproducir' in pedido:
            hablar('Buena idea, ya comienzo a reproducirlo')
            pywhatkit.playonyt(pedido)
        elif 'broma' in pedido:
            hablar(pyjokes.get_joke('es'))
        elif 'precio de las acciones' in pedido:
            accion = pedido.split('de')[-1].strip()

            cartera = {
                'apple': 'APPL',
                'amazon': 'AMZN',
                'google': 'GOOGL'
            }

            try:
                accion_buscada = cartera[accion]
                accion_buscada = yfinance.Ticker(accion_buscada)
                precio_actual = accion_buscada.info['regularMarketPrice']
                hablar(f'La encontre, el precio de {accion} es {precio_actual}')
            except:
                hablar('Perdón pero no la he encontrado')
                raise
        elif 'salir' in pedido:
            hablar('Me voy a descansar, adios')
            break

centro_pedidos()
