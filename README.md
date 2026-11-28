
# Vision Portal – Computer Vision Web Application

A Flask-based Computer Vision web application that performs Image Classification and Object Detection using YOLO models.

## Project Overview

Vision Portal is a web application designed to analyze uploaded images through two computer vision tasks:

1. **Image Classification:** Predicts the most likely image categories and displays confidence scores.
2. **Object Detection:** Identifies multiple objects in an image and displays their labels, confidence scores, and bounding boxes.

The application also provides user authentication through email OTP verification and maintains an analysis history.

## Key Features

- User registration and login
- Email OTP verification
- Image upload and preview
- Image classification
- Object detection
- Confidence score visualization
- Analysis history
- Flask-based web interface

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| YOLO / Ultralytics | Computer vision models |
| HTML5 | Frontend structure |
| CSS3 | Styling |
| JavaScript | Frontend interactions |
| SQLite | Database |
| SQLAlchemy | Database management |
| SMTP | Email OTP delivery |

## Project Structure

```text
Vision-Portal/
│
├── app.py
├── vision.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── app.js
│   └── uploads/
│
└── templates/
    ├── base.html
    ├── dashboard.html
    ├── classify.html
    ├── detect.html
    ├── history.html
    ├── result.html
    ├── signin.html
    ├── signup.html
    ├── verify.html
    └── verify_login.html
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/klaus120625/Vision-Portal.git
cd Vision-Portal
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create your `.env` file:

```powershell
Copy-Item .env.example .env
```

Configure your Gmail SMTP credentials and application secret in `.env`.

Never upload your `.env` file or email credentials to GitHub.

### 6. Run the application

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000
```

## Application Modules

### Image Classification
Analyzes an uploaded image and returns predicted categories with confidence percentages.

### Object Detection
Detects objects within an uploaded image and identifies them using bounding boxes and confidence scores.

### Authentication
Provides user registration, login and email-based OTP verification.

### Analysis History
Maintains records of previous classification and detection analyses.

## Future Enhancements

- Downloadable analysis reports
- Dashboard analytics
- Improved model performance
- Cloud deployment
- Additional computer vision models

## Author

**Klaus120625**

GitHub: https://github.com/klaus120625

---

⭐ If you find this project interesting, feel free to explore the repository!


## Application Screenshots

### Login Page
![Login](screenshots/login.png)

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Image Classification
![Classification](screenshots/classification.png)

### Object Detection
![Object Detection](screenshots/object-detection.png)

### Analysis History
![Analysis History](screenshots/history.png)