# Driver Monitoring System 🚗👁️

This project detects driver drowsiness and allows **voice-activated emergency alerts**.  
If the driver closes their eyes for more than 10 seconds or says "help", an SMS is sent via **Twilio** to an emergency contact.

---

## ⚡ Features
- Face & Eye detection using OpenCV
- Detects prolonged eye closure (drowsiness/unconsciousness)
- Voice recognition for "help" commands
- Sends SMS emergency alerts via Twilio
- Text-to-speech audio warnings

---

## 🛠 Setup Instructions
1. Clone this repository:
   ```bash
   git clone https://github.com/your-username/driver-monitoring-system.git
   cd driver-monitoring-system
2. Install dependencies:

pip install -r requirements.txt

3. Create a .env file based on .env.example and add your Twilio credentials.

4. Run the program:
python driver_monitor.py