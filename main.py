# ------------------------------ Voice Based Email System For Visually Impaired (Javis Email) --------------------------------------- 
import speech_recognition as sr # وحدة لتحويل الصوت إلى نص باستخدام تقنيات التعرف على الصوت.
import pyttsx3 #مكتبة تمكن من تحويل النص إلى صوت باستخدام محرك Text-to-Speech (TTS).
import smtplib #وحدة للتفاعل مع بروتوكول البريد الإلكتروني SMTP لإرسال البريد الإلكتروني.
import getpass # وحدة لإخفاء إدخال كلمة المرور أثناء الإدخال.
import imaplib #وحدة للتفاعل مع بروتوكول البريد الإلكتروني IMAP لاسترجاع البريد الإلكتروني.
import email #وحدة لتحليل وتكوين الرسائل الإلكترونية
import tkinter as tk # وحدة لبناء واجهات رسومية.
from tkinter import * # مكتبة للتعامل مع الصور.
from tkinter.simpledialog import askstring
from PIL import Image, ImageTk # مكتبة للتعامل مع الصور.
import langid #وحدة لتحديد لغة النص.
import arabic_reshaper # مكتبة لإعادة تشكيل النصوص باللغة العربية
import imageio # مكتبة للتعامل مع الصور المتحركة (GIF).
from translate import Translator #Translator من translate: وحدة للترجم
# تعريف الكلاس Jarvis
class Jarvis:
    def __init__(self, root):
        # إعداد المتغيرات الأساسية للكلاس
        self.email_address = None
        self.password = None
        self.app_password = "your-password"
        self.root = root
        # إنشاء العناصر الرسومية في الواجهة
        self.create_widgets()

    def listen(self):
        # تحويل الصوت إلى نص
        r = sr.Recognizer()
        with sr.Microphone() as source:
            print("Listening...")
            self.speak("I am now, listening...")
            audio = r.listen(source)
        try:
            command = r.recognize_google(audio)
            print("User said:", command)
        except sr.UnknownValueError:
            print("Couldn't understand audio!")
            command = ""
        return command

    def speak(self, text):
        # تحويل النص إلى صوت
        engine = pyttsx3.init()
        engine.setProperty('rate', 200)
        engine.say(text)
        engine.runAndWait()

    def decode_header_str(self, header_str):
         # فك تشفير سلسلة العنوان في البريد الإلكتروني
        decoded_str, encoding = email.header.decode_header(header_str)[0]
        if encoding:
            return decoded_str.decode(encoding, errors='ignore')
        else:
            return decoded_str

    def get_email_body(self, email_message):
        try:
            if email_message.is_multipart():
                body = ""
                for part in email_message.walk():
                    content_type = part.get_content_type()
                    if content_type == "text/plain":
                        body += part.get_payload(decode=True).decode("utf-8", errors='ignore')
                    elif content_type == "text/html":
                        # إدارة محتوى HTML إذا لزم الأمر
                        pass
                return body
            else:
                return self.decode_header_str(email_message.get_payload())
        except Exception as e:
            print(f"An error occurred while decoding email body: {e}")
            return ""

    def fetch_emails(self):
        # الاتصال بخادم البريد الإلكتروني لاسترجاع البريد
        try:
            mail = imaplib.IMAP4_SSL("outlook.office365.com")
            mail.login(self.email_address, self.password)
            mail.select("inbox")
            result, data = mail.search(None, "ALL")
            email_stack = []
            for num in data[0].split():
                result, message_data = mail.fetch(num, "(RFC822)")
                raw_email = message_data[0][1]
                msg = email.message_from_bytes(raw_email)
                subject = self.decode_header_str(msg["subject"])
                body = self.get_email_body(msg)
                lang = langid.classify(body)[0]
                email_stack.append({"subject": subject, "body": body, "lang": lang})
            mail.logout()
            return email_stack
        except Exception as e:
            print(f"An error occurred while fetching emails: {e}")
            return []

    def search_emails(self, email_stack, keyword):
        # البحث في البريد الإلكتروني باستخدام كلمة مفتاحية
        results = []
        for email in email_stack:
            if keyword.lower() in email["body"].lower():
                results.append(email)
        return results
    
    def send_email(self):
        # إرسال بريد إلكتروني
        self.speak("Please select your Recipient Email using the keyboard:")

        # الحصول على عنوان المرسل من المستخدم
        recipient = askstring("Recipient Email", "Please select your Recipient Email using the keyboard:")

        # الحصول على عنوان الرسالة صوتيًا
        self.speak("Please say the email subject:")
        subject = self.listen()

        # الحصول على جسم الرسالة صوتيًا
        self.speak("Please say the email body:")
        body = self.listen()

        try:
            smtp = smtplib.SMTP("smtp.office365.com", 587)
            smtp.starttls()
            smtp.login(self.email_address, self.password)
            message = f"Subject: {subject}\n\n{body}"
            smtp.sendmail(self.email_address, recipient, message)
            smtp.quit()
            # إعلان نجاح إرسال البريد الإلكتروني
            self.speak("Email sent successfully!")
        except Exception as e:
            print(f"An error occurred while sending the email: {e}")
            # إعلان فشل إرسال البريد الإلكتروني
            self.speak("Sorry, there was an error sending the email. Please try again.")

    def read_emails(self, email_stack):
        # قراءة البريد الإلكتروني
        for i, email_data in enumerate(email_stack, start=1):
            lang = email_data["lang"]
            sender = email_data.get('From', 'Unknown Sender')  # تصحيح الحصول على عنوان المرسل
            subject = arabic_reshaper.reshape(email_data['subject']) if lang == 'ar' else email_data['subject']
            body = arabic_reshaper.reshape(email_data['body']) if lang == 'ar' else email_data['body']

            # قراءة عنوان المرسل
            self.speak(f"You have a message from {sender}")

            # قراءة عنوان الرسالة
            self.speak(f"Subject: {subject}")

            # ترجمة النصوص العربية في البريد الإلكتروني إلى الإنجليزية
            if lang == 'ar':
                translator = Translator()
                translated_body = translator.translate(body, src=lang, dest='en').text
                self.speak(f"Translated Body: {translated_body}")
            else:
                # قراءة جسم الرسالة باللغة الأصلية
                self.speak(f"Body: {body}")

            self.speak("Would you like me to continue reading? Say 'Yes' or 'No'")
            response = self.listen()
            if "no" in response.lower():
                break

    def check_inbox(self):
        # فحص البريد الوارد وإعلان عن عدد الرسائل
        mail = imaplib.IMAP4_SSL('outlook.office365.com', 993)
        mail.login(self.email_address, self.password)
        mail.select('inbox')
        status, messages = mail.search(None, 'ALL')
        messages = messages[0].split()
        if not messages:
            self.speak("Your inbox is empty.")
        else:
            self.speak(f"You have {len(messages)} messages in your inbox.")
        mail.close()
        mail.logout()

    def set_credentials(self):
        # استلام عنوان البريد الإلكتروني وكلمة المرور من المستخدم
        self.speak("Please Enter your Outlook email address using the keyboard")
        email_entry = askstring("Email Address", "Enter your Outlook email address:")
        self.speak("Please Enter your password using the keyboard")
        password_entry = askstring("Password", "Enter your password:", show='*')
        self.email_address = email_entry
        self.password = password_entry
        self.speak("Credentials Received Successfully")

    def start(self):
        # بدء تشغيل الواجهة الصوتية لـ Jarvis للتعامل مع الأوامر
        self.speak("Hello! I am Jarvis, your personal voice assistant. How may I assist you?")
        self.set_credentials()
        while True:
            command = self.listen()
            if "send email" in command:
                self.speak("Sending Email...")
                self.send_email()
            elif "read emails" in command or "show emails" in command:
                self.speak("Reading your emails!")
                email_stack = self.fetch_emails()
                self.read_emails(email_stack)
            elif "inbox" in command:
                self.speak("Checking your inbox...")
                self.check_inbox()
            elif "exit" in command or "goodbye" in command:
                self.speak("Goodbye!")
                break
            else:
                self.speak("Sorry, I didn't understand the command. Please try again.")

    def on_space_key_press(self, event):
        # التفاعل مع ضغطة مفتاح المسافة
        if event.keysym == 'space':
            self.start()

    def on_esc_key_press(self, event):
        # التفاعل مع ضغطة مفتاح الهروب (Esc)
        if event.keysym == 'Escape':
            sys.exit(0)

    def create_widgets(self):
        # إعداد عناصر واجهة المستخدم
        gif_frames = imageio.mimread(r"C:\Users\hp\Desktop\jarvis email\JarvisEmail - abdalla salah -ala fteh alrhman\UI\Jarvis_Gui.gif")
        self.gif_photos = [ImageTk.PhotoImage(Image.fromarray(frame)) for frame in gif_frames]

        self.canvas = tk.Canvas(self.root, width=720, height=405)
        self.canvas.pack(fill="both", expand=True)

        self.image_item = self.canvas.create_image(0, 0, image=self.gif_photos[0], anchor="nw")

        self.entry = tk.Entry(self.root, font=("Arial", 14))
        self.entry.pack(pady=10)

        self.entry.bind("<Return>", self.on_return_key_press)

    def on_return_key_press(self, event):
        # التفاعل مع ضغطة مفتاح Enter في حقل الإدخال
        command = self.entry.get()
        self.entry.delete(0, tk.END)
        if not command:
            command = self.listen()
        if "hello" in command:
            self.speak("Hello! How can I assist you?")
        elif "goodbye" in command:
            self.speak("Goodbye!")
            self.root.quit()
        else:
            self.speak("Sorry, I didn't understand the command. Please try again.")

    def update_frame(self, frame_idx=0):
        # تحديث إطار الصور في واجهة المستخدم بشكل دوري
        self.canvas.itemconfig(self.image_item, image=self.gif_photos[frame_idx])
        next_frame_idx = (frame_idx + 1) % len(self.gif_photos)
        self.root.after(100, self.update_frame, next_frame_idx)
# تشغيل التطبيق عند تشغيل البرنامج
if __name__ == "__main__":
    root = tk.Tk()
    root.geometry('720x405')
    
    j = Jarvis(root)

    root.after(0, j.update_frame)

    root.bind("<space>", j.on_space_key_press)
    root.bind("<Escape>", j.on_esc_key_press)

    entry = tk.Entry(root, show="")
    entry.pack()

    root.mainloop()
