# Voice Based Email System For Visually Impaired

An AI-powered voice-controlled email system that enables blind and visually impaired users to manage their emails independently using only voice commands and Braille keyboard.

## Author
Abdalla Salaheldin Abdalla Ghilani
BSc in Information Technology - 2024

## Features
- Voice command to read inbox emails aloud
- Send emails by voice without keyboard
- Reply, Delete, and Search emails by voice
- Text-to-Speech feedback for every action
- Fully hands-free operation

## Security & Accessibility Features
- Braille Keyboard Support: Blind users can type using raised-dots Braille keyboard
- Password Masking: Password appears as **** on screen, never spoken aloud
- Hybrid Mode: Voice for navigation + Braille Keyboard for secure typing

## Technologies Used
- Python
- SpeechRecognition 3.10.0 - Speech to Text
- pyttsx3 2.90 & gTTS 2.4.0 - Text to Speech
- PyAudio 0.2.13 - Microphone input
- PyQt5 - Graphical User Interface
- Google Gmail API - Secure email access

## How It Works
1. User speaks command: "Read my emails"
2. SpeechRecognition converts voice to text
3. NLP understands intent: Read / Send / Reply
4. System reads email aloud using TTS or sends email via Gmail API
5. System confirms action by voice

## Installation
pip install -r requirements.txt
python main.py
