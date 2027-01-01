class Voice:
    def __init__(self):
        import pyttsx3
        import speech_recognition as sr

        self.sr = sr
        self.recognizer = sr.Recognizer()
        self.recognizer.operation_timeout = 10
        self.microphone = sr.Microphone()
        self.engine = pyttsx3.init()

    def listen(self):
        with self.microphone as source:
            try:
                clip = self.recognizer.listen(source, timeout=6, phrase_time_limit=12)
            except self.sr.WaitTimeoutError:
                return ""
        try:
            return self.recognizer.recognize_google(clip, language="en-US")
        except self.sr.UnknownValueError:
            return ""
        except self.sr.RequestError as error:
            raise RuntimeError("Speech recognition unavailable") from error

    def say(self, message):
        self.engine.say(message)
        self.engine.runAndWait()
