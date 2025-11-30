from flask import Flask, render_template, request, jsonify
from groq import Groq
import os
from dotenv import load_dotenv
import urllib.parse

load_dotenv()

app = Flask(__name__)

# Initialize Groq Client
# Note: In a production environment, use environment variables for keys
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

@app.route('/book_appointment', methods=['POST'])
def book_appointment():
    data = request.json
    # Get doctor's WhatsApp number from env
    whatsapp_number = os.getenv('WHATSAPP_NUMBER')
    if not whatsapp_number:
        error_message = (
            "500 Internal Server Error: The WHATSAPP_NUMBER environment variable is not set. "
            "Please create a .env file in your project folder and add the line: "
            "WHATSAPP_NUMBER='+919876543210'"
        )
        return error_message, 500
    # Format message
    message = (
        f"*New Appointment Request*\n\n"
        f"*Name:* {data.get('firstName')} {data.get('lastName')}\n"
        f"*Email:* {data.get('email')}\n"
        f"*Phone:* {data.get('phone')}\n"
        f"*Date:* {data.get('appointmentDate')}\n"
        f"*Time:* {data.get('appointmentTime')}\n"
        f"*Type:* {data.get('consultationType')}\n"
        f"*Message:* {data.get('message', 'N/A')}"
    )
    encoded_message = urllib.parse.quote(message)
    whatsapp_url = f"https://wa.me/{whatsapp_number}?text={encoded_message}"
    return jsonify({'whatsapp_url': whatsapp_url})

@app.route('/favicon.ico')
def favicon():
    return '', 204


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/appointment')
def appointment():
    return render_template('appointment.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/ai')
def ai():
    return render_template('ai.html')

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    user_message = data.get('message')
    
    if not user_message:
        return jsonify({'error': 'No message provided'}), 400

    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful AI assistant for Dr. Sushmita Gumber's Aryudic practice. Answer questions about Aryudic medicine, appointments, and services politely and concisely."
                },
                {
                    "role": "user",
                    "content": user_message,
                }
            ],
            model="openai/gpt-oss-20b",
        )
        bot_response = chat_completion.choices[0].message.content
        return jsonify({'response': bot_response})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
