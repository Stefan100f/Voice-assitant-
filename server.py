import base64
import json
from flask import Flask, render_template, request
from worker import speech_to_text, text_to_speech, openai_process_message
from flask_cors import CORS
import os

app = Flask(__name__)
cors = CORS(app, resources={r"/*": {"origins": "*"}})


@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')


@app.route('/speech-to-text', methods=['POST'])
def speech_to_text_route():
    print("processing speech-to-text")
    audio_binary = request.data
    text = speech_to_text(audio_binary)

    response = app.response_class(
        response=json.dumps({'text': text}),
        status=200,
        mimetype='application/json'
    )
    print(response)
    print(response.data)
    return response


@app.route('/text-to-speech', methods=['POST'])
def text_to_speech_route():
    print("processing text-to-speech")
    data = request.json
    text = data.get('text')
    voice = data.get('voice')

    response_audio = text_to_speech(text, voice)

    response = app.response_class(
        response=response_audio,
        status=200,
        mimetype='audio/mpeg'
    )
    return response


@app.route('/process-message', methods=['POST'])
def process_message_route():
    user_message = request.json.get('userMessage')
    voice = request.json.get('voice')
    print('user_message:', user_message)
    print('voice:', voice)

    openai_response = openai_process_message(user_message)
    openai_response_text = openai_response.get('content')

    # Limpia espacios extra en la respuesta
    openai_response_text = ' '.join(openai_response_text.split())

    openai_response_speech = text_to_speech(openai_response_text, voice)
    openai_response_speech = base64.b64encode(openai_response_speech).decode('utf-8')

    response = app.response_class(
        response=json.dumps({
            'openaiResponseText': openai_response_text,
            'openaiResponseSpeech': openai_response_speech
        }),
        status=200,
        mimetype='application/json'
    )
    return response


if __name__ == "__main__":
    app.run(port=8000, host='0.0.0.0')
