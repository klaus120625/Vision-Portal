# Vision Portal
Flask computer-vision website with email-only OTP signup and sign-in, object detection (upload/webcam), image classification (upload), and per-user history.

## Windows setup
1. Install Python 3.10/3.11 64-bit.
2. In VS Code terminal run `py -m venv .venv`, activate it, then run `py -m pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and fill in your Gmail SMTP settings.
4. Run `py app.py`, then open http://127.0.0.1:5000.

## Gmail email verification
Enable Google 2-Step Verification and create a Google App Password. Put it in SMTP_PASSWORD without spaces. Port 587 uses STARTTLS; port 465 uses SSL. SMS/Twilio is not used.

YOLO11 detection/classification weights download automatically on first use. The current default weights are general-purpose models, not a potato-leaf disease-trained model. Use a production WSGI server, HTTPS, rate limits, CSRF protection, and secure upload retention before deploying publicly.
