import cv2
import time
import pyttsx3
from twilio.rest import Client
import speech_recognition as sr
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Twilio Configuration (from .env file)
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")
EMERGENCY_CONTACT = os.getenv("EMERGENCY_CONTACT")

# Initialize Twilio Client
client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

# Initialize Text-to-Speech Engine
engine = pyttsx3.init()

# Load Haar cascades for face and eye detection
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_eye.xml")

# Initialize Speech Recognition
recognizer = sr.Recognizer()
microphone = sr.Microphone()

# Open the camera
camera = cv2.VideoCapture(0)

# Tracking closed eyes duration
start_time = None

# Function to send emergency message
def send_emergency_message():
    try:
        message = client.messages.create(
            body="🚨 URGENT: The driver may be in danger. Please check immediately!",
            from_=TWILIO_PHONE_NUMBER,
            to=EMERGENCY_CONTACT
        )
        print(f"🚨 Emergency message sent! SID: {message.sid}")
    except Exception as e:
        print(f"⚠️ Failed to send message: {e}")

# Function to listen for "help" or related phrases
def listen_for_help():
    with microphone as source:
        print("🎙️ Listening for 'help' or related phrases...")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)
        try:
            command = recognizer.recognize_google(audio).lower()
            print(f"Recognized: {command}")
            if "help" in command or "please help me" in command:
                print("🚨 Help requested!")
                engine.say("Help request received. Sending emergency message.")
                engine.runAndWait()
                send_emergency_message()
        except sr.UnknownValueError:
            print("⚠️ Could not understand the audio.")
        except sr.RequestError as e:
            print(f"⚠️ Could not request results from Google Speech Recognition service; {e}")

# Monitoring loop
print("🚗 Monitoring the driver...")

while True:
    ret, frame = camera.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.1, 4)
    eyes_detected = False

    for (x, y, w, h) in faces:
        roi_gray = gray[y:y+h, x:x+w]
        roi_color = frame[y:y+h, x:x+w]

        eyes = eye_cascade.detectMultiScale(roi_gray)
        if len(eyes) > 0:
            eyes_detected = True
            start_time = None  # Reset timer if eyes are open

    # If eyes are closed, start the timer
    if not eyes_detected:
        if start_time is None:
            start_time = time.time()
        elif time.time() - start_time > 10:  # 10 seconds threshold
            print("🚨 Driver appears to be unconscious!")
            engine.say("Wake up! You are falling asleep!")
            engine.runAndWait()
            send_emergency_message()
            break

    # Listen for help command
    listen_for_help()

    # Display video feed
    cv2.imshow("Driver Monitoring", frame)

    # Press 'q' to exit manually
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
camera.release()
cv2.destroyAllWindows()
