import threading
import winsound
import cv2
import imutils
import time
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def send_email_alert():
    sender_email = "amankhanak4017@gmail.com"          
    sender_password = "vtko yirg bnia whmc"          
    receiver_email = "amanlala40443@gmail.com"    

    subject = "🚨 Motion Detected Alert!"
    message = "Motion detected by your camera! Please check immediately."

    try:
        msg = MIMEMultipart()
        msg["From"] = sender_email
        msg["To"] = receiver_email
        msg["Subject"] = subject
        msg.attach(MIMEText(message, "plain"))

        # Gmail SMTP server
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, receiver_email, msg.as_string())
        server.quit()

        print("📧 Email alert sent successfully!")

    except Exception as e:
        print(f"❌ Failed to send email: {e}")


# ---------------- CAMERA SETUP ---------------- #

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 600)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 800)

_, start_frame = cap.read()
start_frame = imutils.resize(start_frame, width=500)
start_frame = cv2.cvtColor(start_frame, cv2.COLOR_BGR2GRAY)
start_frame = cv2.GaussianBlur(start_frame, (21, 21), 0)

alarm = False
alarm_mode = False
alarm_counter = 0

# ---------------- ALARM SOUND ---------------- #

def beep_alarm():
    global alarm
    print("🔔 Alarm triggered!")
    for _ in range(10):
        winsound.Beep(2000, 1000)
    alarm = False


# ---------------- MAIN LOOP ---------------- #

while True:
    _, frame = cap.read()
    frame = imutils.resize(frame, width=500)

    if alarm_mode:
        frame_bw = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        frame_bw = cv2.GaussianBlur(frame_bw, (3, 3), 0)
        difference = cv2.absdiff(frame_bw, start_frame)
        threshold = cv2.threshold(difference, 25, 255, cv2.THRESH_BINARY)[1]
        start_frame = frame_bw

        if threshold.sum() > 1000000:
            alarm_counter += 1
        else:
            if alarm_counter > 0:
                alarm_counter -= 1

        cv2.imshow("Cam", threshold)
    else:
        cv2.imshow("Cam", frame)

    # Trigger alarm
    if alarm_counter > 20:
        if not alarm:
            alarm = True
            threading.Thread(target=beep_alarm, daemon=True).start()
            threading.Thread(target=send_email_alert, daemon=True).start()

    key_pressed = cv2.waitKey(30)
    if key_pressed == ord("s"):
        alarm_mode = not alarm_mode
        alarm_counter = 0
        print(f"Alarm mode: {'ON' if alarm_mode else 'OFF'}")

    if key_pressed == ord("q"):
        alarm_mode = False
        break

cap.release()
cv2.destroyAllWindows()
