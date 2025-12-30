from dotenv import load_dotenv

# from datetime import datetime
import os
from pathlib import Path

# poetry add --group dev python-dotenv
# poetry add "azure-cognitiveservices-speech>=1.3,<2.0"

# Import namespaces
import azure.cognitiveservices.speech as speech_sdk


# https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support?tabs=stt
# https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support?tabs=tts


def main():
    try:
        global speech_config
        global translation_config

        # Get Configuration Settings
        ENV_PATH = Path(__file__).resolve().parent / ".env"  # Path to .env file
        load_dotenv(dotenv_path=ENV_PATH)  # Load .env file

        cog_key = os.getenv("COG_SERVICE_KEY")  # Get Cognitive Services key
        cog_region = os.getenv("COG_SERVICE_REGION")  # Get Cognitive Services region

        # Configure translation
        translation_config = speech_sdk.translation.SpeechTranslationConfig(
            cog_key, cog_region
        )

        # Set source language
        source_languages = {
            "en": "en-US",
            "es": "es-CO",
            "fr": "fr-FR",
            "hi": "hi-IN",
        }

        source = input(
            "Idioma de entrada:\n en = Inglés\n es = Español\n"
            + "fr = Francés\n hi = Hindi\n"
            + "Escriba cualquier otra cosa para detener el programa\n"
        ).lower()  # Get source language from user

        if source not in source_languages:
            print("Idioma de entrada no válido. Finalizando el programa.")
            return

        translation_config.speech_recognition_language = source_languages.get(
            source, "en-US"
        )  # Este es el idioma de entrada

        # Estos son los idiomas de salida
        translation_config.add_target_language("fr")  # French
        translation_config.add_target_language("es")  # Spanish
        translation_config.add_target_language("hi")  # Hindi
        translation_config.add_target_language("en")  # Hindi

        print(
            "Listo para traducir desde ", translation_config.speech_recognition_language
        )  # Print the source language

        # Configure speech
        speech_config = speech_sdk.SpeechConfig(
            cog_key, cog_region
        )  # Set voice for synthesis

        # Get user input
        targetLanguage = ""
        while targetLanguage != "quit":
            targetLanguage = input(
                "\nEscriba el idioma destino\n fr = French\n es = Español\n"
                + "hi = Hindi\n en = English\n"
                + "Escriba cualquier otra cosa para detener el programa\n"
            ).lower()
            if targetLanguage in translation_config.target_languages:
                Translate(targetLanguage)
            else:
                targetLanguage = "quit"

    except Exception as ex:
        print(ex)


def Translate(targetLanguage):
    translation = ""  # Initialize translation variable

    # Translate speech
    audio_config = speech_sdk.AudioConfig(
        use_default_microphone=True
    )  # Use default microphone

    translator = speech_sdk.translation.TranslationRecognizer(
        translation_config, audio_config=audio_config
    )  # Create translator

    print("Habla ahora...")

    result = translator.recognize_once_async().get()  # Start translation
    print('Traduciendo "{}"'.format(result.text))  # Print recognized text

    translation = result.translations[targetLanguage]  # Get translation
    print(translation)  # Print translation

    # Synthesize translation
    voices = {
        "fr": "fr-FR-HenriNeural",
        "es": "es-CO-GonzaloNeural",
        "hi": "hi-IN-MadhurNeural",
        "en": "en-US-JennyNeural",
    }  # Voice mapping

    speech_config.speech_synthesis_voice_name = voices.get(targetLanguage)  # Set voice
    speech_synthesizer = speech_sdk.SpeechSynthesizer(
        speech_config
    )  # Create synthesizer

    speak = speech_synthesizer.speak_text_async(translation).get()  # Synthesize speech

    if (
        speak.reason != speech_sdk.ResultReason.SynthesizingAudioCompleted
    ):  # Check result
        print(speak.reason)


if __name__ == "__main__":
    main()
