import os
import base64

from flask import Flask, render_template, request
from gtts import gTTS
from dotenv import load_dotenv
from sarvamai import SarvamAI

load_dotenv()

app = Flask(__name__)

client = SarvamAI(
    api_subscription_key=os.getenv("SARVAM_API_KEY")
)

voice_id = os.getenv("SARVAM_VOICE_ID")

if not voice_id and os.path.exists("voice_id.txt"):
    with open("voice_id.txt", "r") as f:
        voice_id = f.read().strip()


@app.route("/", methods=["GET", "POST"])
def home():

    audio_file = None
    error = None

    if request.method == "POST":

        submitted_text = request.form.get("text", "").strip()
        speech_type = request.form.get("speech_type", "standard")
        language = request.form.get("language", "en-IN")

        if submitted_text:

            try:
                if speech_type == "standard":

                    speech = gTTS(submitted_text)
                    speech.save("static/output.mp3")
                    audio_file = "output.mp3"

                elif speech_type == "cloned":

                    if not voice_id:
                        raise ValueError("Cloned voice is not configured.")

                    response = client.voice_cloning.convert(
                        voice_id=voice_id,
                        text=submitted_text,
                        language_code=language
                    )

                    audio_data = base64.b64decode(response.audio_b64)

                    audio_name = "cloned_voice.wav"

                    with open("static/" + audio_name, "wb") as f:
                        f.write(audio_data)

                    audio_file = audio_name

            except Exception as e:
                error = str(e)

    return render_template(
        "index.html",
        audio_file=audio_file,
        error=error
    )


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
