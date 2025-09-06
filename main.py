# main.py
from fastapi import FastAPI,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from Head.Brain import brain
from Head.wake_word import WakeWordDetector
from fastapi import FastAPI, UploadFile, File
import uvicorn
import cv2
import numpy as np
import tensorflow as tf
from PIL import Image
import io

class Utterance(BaseModel):
    text:str

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://192.168.1.6:3000", "http://localhost:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/utterance")
async def handle_utterance(payload:Utterance):
    print("metamorph")
    try:
        result = brain(payload.text)
        return {"ok":True,"result":result}

    except Exception as e:
        print("Error handling utterance:",e)
        raise HTTPException(status_code=500,detail="server error")

@app.get("/ping")
async def ping():
    return{"ok":True,"msg":"pong"}



# Load CNN model
model = tf.keras.models.load_model(r"C:\Users\DELL\Downloads\emotion_cnn.h5")
emotion_labels = ["Angry", "Disgust", "Fear", "Happy", "Sad", "Surprise", "Neutral"]
@app.get("/")
async def predict1():
   
    return {
       "message":"welcome"
    }


@app.post("/predict/")
async def predict(file: UploadFile = File(...)):
    # Read image
    
    contents = await file.read()
    
    img = Image.open(io.BytesIO(contents)).convert("L")  # grayscale
    img = img.resize((48, 48))
    img = np.array(img).astype("float32") / 255.0
    img = np.expand_dims(img, axis=-1)
    img = np.expand_dims(img, axis=0)

    # Predict
    predictions = model.predict(img, verbose=0)[0]
    max_index = int(np.argmax(predictions))
    emotion = emotion_labels[max_index]
    probabilities = {label: float(predictions[i]) for i, label in enumerate(emotion_labels)}

    print(f"Predicted: {emotion}, Probabilities: {probabilities}")

    return {
        "emotion": emotion,
        "probabilities": probabilities
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)






# def main():
#     detector = WakeWordDetector()
#     try:
#         while True:
#             # 1. Wait for wake word
#             if detector.detect():
#                 # 2. Start Brain
#                 brain()
#                 print("🛑 Session ended. Waiting for wake word again...")
#     except KeyboardInterrupt:
#         print("\n🛑 Exiting assistant...")
#     finally:
#         detector.cleanup()

# if __name__ == "__main__":
#     main()
