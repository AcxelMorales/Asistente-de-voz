from typing import Optional
import pyttsx3
import speech_recognition as sr
import pywhatkit
import yfinance
import pyjokes
import webbrowser
import datetime
import wikipedia
import logging

# Configuración de logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class AsistenteVoz:
    """Clase para manejar el asistente de voz con todas sus funcionalidades."""

    def __init__(self, driver: str = 'nsss', voz: str = 'com.apple.eloquence.es-MX.Reed'):
        self.motor = None
        self.driver = driver
        self.voz = voz
        self.reconocedor = sr.Recognizer()
        self.reconocedor.pause_threshold = 0.8
        self.ejecutando = False

        # Diccionario de acciones para mejorar el mantenimiento
        self.cartera_acciones = {
            'apple': 'AAPL',  # Corregido el ticker
            'amazon': 'AMZN',
            'google': 'GOOGL',
            'microsoft': 'MSFT',
            'tesla': 'TSLA'
        }

        self.calendario = {
            0: 'Lunes', 1: 'Martes', 2: 'Miércoles', 3: 'Jueves',
            4: 'Viernes', 5: 'Sábado', 6: 'Domingo'
        }

        self._inicializar_motor()

    def _inicializar_motor(self) -> None:
        """Inicializa el motor de texto a voz una sola vez."""
        try:
            self.motor = pyttsx3.init(driverName=self.driver)
            self.motor.setProperty('voice', self.voz)
            logger.info("Motor de voz inicializado correctamente")
        except Exception as e:
            logger.error(f"Error al inicializar el motor de voz: {e}")
            raise

    def hablar(self, mensaje: str) -> None:
        """Convierte texto a voz."""
        if not self.motor:
            logger.error("Motor de voz no inicializado")
            return

        try:
            logger.info(f"Hablando: {mensaje}")
            self.motor.say(mensaje)
            self.motor.runAndWait()
        except Exception as e:
            logger.error(f"Error al hablar: {e}")

    def transformar_audio_texto(self) -> Optional[str]:
        """Escucha el micrófono y convierte el audio a texto."""
        try:
            with sr.Microphone() as origen:
                logger.info("Escuchando...")
                print("Ya puedes hablar")

                audio = self.reconocedor.listen(origen, timeout=5, phrase_time_limit=10)
                pedido = self.reconocedor.recognize_google(audio, language='es-mx')

                logger.info(f"Dijiste: {pedido}")
                print(f"Dijiste: {pedido}")
                return pedido.lower()

        except sr.WaitTimeoutError:
            logger.warning("Tiempo de espera agotado")
            return None
        except sr.UnknownValueError:
            logger.warning("No se entendió el audio")
            print("No entendí, ¿puedes repetir?")
            return None
        except sr.RequestError as e:
            logger.error(f"Error en el servicio de reconocimiento: {e}")
            print("Hay un problema con el servicio de reconocimiento")
            return None

    def obtener_saludo(self) -> str:
        """Genera un saludo apropiado según la hora del día."""
        hora_actual = datetime.datetime.now().hour

        if hora_actual < 6 or hora_actual > 20:
            return 'Buenas noches'
        elif 6 <= hora_actual < 13:
            return 'Buenos días'
        else:
            return 'Buenas tardes'

    def saludo_inicial(self) -> None:
        """Realiza el saludo inicial al usuario."""
        saludo = self.obtener_saludo()
        mensaje = f'{saludo}, soy tu asistente virtual. ¿En qué te puedo ayudar?'
        self.hablar(mensaje)

    def pedir_dia(self) -> None:
        """Informa el día de la semana actual."""
        dia = datetime.date.today()
        dia_semana = self.calendario[dia.weekday()]
        self.hablar(f'Hoy es {dia_semana}, {dia.day} de {dia.strftime("%B")} de {dia.year}')

    def pedir_hora(self) -> None:
        """Informa la hora actual."""
        ahora = datetime.datetime.now()
        mensaje = f'Son las {ahora.hour} horas con {ahora.minute} minutos'
        self.hablar(mensaje)

    def abrir_youtube(self) -> None:
        """Abre YouTube en el navegador."""
        self.hablar('Abriendo YouTube')
        webbrowser.open('https://www.youtube.com')

    def abrir_navegador(self) -> None:
        """Abre el navegador."""
        self.hablar('Abriendo el navegador')
        webbrowser.open('https://www.google.com')

    def buscar_wikipedia(self, termino: str) -> None:
        """Busca información en Wikipedia."""
        try:
            self.hablar('Buscando en Wikipedia')
            wikipedia.set_lang('es')
            resultado = wikipedia.summary(termino, sentences=2)
            self.hablar('Según Wikipedia:')
            self.hablar(resultado)
        except wikipedia.exceptions.DisambiguationError:
            self.hablar('Hay varios resultados para esa búsqueda. Por favor, sé más específico')
        except wikipedia.exceptions.PageError:
            self.hablar('No encontré información sobre ese tema en Wikipedia')
        except Exception as e:
            logger.error(f"Error en búsqueda de Wikipedia: {e}")
            self.hablar('Hubo un error al buscar en Wikipedia')

    def buscar_internet(self, termino: str) -> None:
        """Busca información en internet."""
        self.hablar('Buscando en internet')
        pywhatkit.search(termino)
        self.hablar('Esto es lo que encontré')

    def reproducir_video(self, termino: str) -> None:
        """Reproduce un video en YouTube."""
        self.hablar('Reproduciendo en YouTube')
        pywhatkit.playonyt(termino)

    def contar_broma(self) -> None:
        """Cuenta un chiste."""
        try:
            broma = pyjokes.get_joke('es')
            self.hablar(broma)
        except Exception:
            self.hablar('Lo siento, no tengo bromas disponibles en este momento')

    def consultar_precio_accion(self, nombre_accion: str) -> None:
        """Consulta el precio de una acción."""
        ticker = self.cartera_acciones.get(nombre_accion.strip())

        if not ticker:
            self.hablar(f'No tengo información sobre {nombre_accion}')
            return

        try:
            accion = yfinance.Ticker(ticker)
            info = accion.info
            precio = info.get('currentPrice') or info.get('regularMarketPrice')

            if precio:
                self.hablar(f'El precio actual de {nombre_accion} es {precio:.2f} dólares')
            else:
                self.hablar('No pude obtener el precio actual')
        except Exception as e:
            logger.error(f"Error al consultar acción: {e}")
            self.hablar('Hubo un error al consultar el precio de la acción')

    def procesar_pedido(self, pedido: str) -> bool:
        """
        Procesa el pedido del usuario y ejecuta la acción correspondiente.
        Retorna False si se debe detener el asistente.
        """
        if not pedido:
            return True

        # Diccionario de comandos y sus funciones
        comandos = {
            'abrir youtube': self.abrir_youtube,
            'abrir navegador': self.abrir_navegador,
            'qué día es': self.pedir_dia,
            'que día es': self.pedir_dia,
            'qué hora es': self.pedir_hora,
            'que hora es': self.pedir_hora,
            'broma': self.contar_broma,
            'chiste': self.contar_broma,
        }

        # Buscar comando exacto
        for comando, funcion in comandos.items():
            if comando in pedido:
                funcion()
                return True

        # Comandos con parámetros
        if 'buscar en wikipedia' in pedido or 'wikipedia' in pedido:
            termino = pedido.replace('buscar en wikipedia', '').replace('wikipedia', '').strip()
            if termino:
                self.buscar_wikipedia(termino)
            return True

        if 'busca en internet' in pedido or 'buscar en internet' in pedido:
            termino = pedido.replace('busca en internet', '').replace('buscar en internet', '').strip()
            if termino:
                self.buscar_internet(termino)
            return True

        if 'reproducir' in pedido or 'reproduce' in pedido:
            termino = pedido.replace('reproducir', '').replace('reproduce', '').strip()
            if termino:
                self.reproducir_video(termino)
            return True

        if 'precio de' in pedido and 'acción' in pedido:
            # Extraer nombre de la acción
            partes = pedido.split('de')
            if len(partes) > 1:
                accion = partes[-1].replace('acción', '').replace('acciones', '').strip()
                self.consultar_precio_accion(accion)
            return True

        if any(palabra in pedido for palabra in ['salir', 'adiós', 'adios', 'terminar', 'cerrar']):
            self.hablar('Hasta pronto, que tengas un buen día')
            return False

        # Si no se reconoce el comando
        self.hablar('No entendí ese comando. ¿Puedes repetirlo de otra forma?')
        return True

    def ejecutar(self) -> None:
        """Ejecuta el bucle principal del asistente."""
        self.ejecutando = True
        self.saludo_inicial()

        while self.ejecutando:
            try:
                pedido = self.transformar_audio_texto()

                if pedido:
                    if not self.procesar_pedido(pedido):
                        self.ejecutando = False

            except KeyboardInterrupt:
                logger.info("Interrupción por teclado")
                self.hablar('Hasta pronto')
                self.ejecutando = False
            except Exception as e:
                logger.error(f"Error inesperado: {e}")
                self.hablar('Ocurrió un error. Intentemos de nuevo')

    def detener(self) -> None:
        """Detiene el asistente y libera recursos."""
        self.ejecutando = False
        if self.motor:
            self.motor.stop()
        logger.info("Asistente detenido")


def main():
    """Función principal para ejecutar el asistente."""
    try:
        asistente = AsistenteVoz()
        asistente.ejecutar()
    except Exception as e:
        logger.error(f"Error fatal: {e}")
        print(f"Error al iniciar el asistente: {e}")


if __name__ == '__main__':
    main()
