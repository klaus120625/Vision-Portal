import os, re, secrets, base64, ssl, smtplib
from pathlib import Path
from datetime import datetime, timedelta
from functools import wraps
from email.message import EmailMessage
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

load_dotenv()
BASE = Path(__file__).resolve().parent
(BASE / "instance").mkdir(exist_ok=True)
UPLOADS = BASE / "static" / "uploads"
UPLOADS.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)
app.config.update(SECRET_KEY=os.getenv("SECRET_KEY", "change-me"), SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL") or f"sqlite:///{BASE/'instance'/'vision_portal.db'}", SQLALCHEMY_TRACK_MODIFICATIONS=False, MAX_CONTENT_LENGTH=12*1024*1024)
db = SQLAlchemy(app)

class User(db.Model):
    id=db.Column(db.Integer, primary_key=True); name=db.Column(db.String(120), nullable=False)
    email=db.Column(db.String(255), unique=True, nullable=False)
    password_hash=db.Column(db.String(255), nullable=False); email_verified=db.Column(db.Boolean, default=False)
class OTP(db.Model):
    id=db.Column(db.Integer, primary_key=True); user_id=db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    channel=db.Column(db.String(10), nullable=False); code_hash=db.Column(db.String(255), nullable=False)
    expires_at=db.Column(db.DateTime, nullable=False); attempts=db.Column(db.Integer, default=0)
class History(db.Model):
    id=db.Column(db.Integer, primary_key=True); user_id=db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    task=db.Column(db.String(40), nullable=False); image_path=db.Column(db.String(500), nullable=False)
    result_text=db.Column(db.Text, nullable=False); created_at=db.Column(db.DateTime, default=datetime.utcnow)
with app.app_context(): db.create_all()

def greeting():
    h=datetime.now().hour
    return "Good morning" if h<12 else "Good afternoon" if h<17 else "Good evening"
def signed_in(fn):
    @wraps(fn)
    def wrapped(*a,**k):
        if not session.get("uid"): flash("Please sign in first.","warning"); return redirect(url_for("signin"))
        return fn(*a,**k)
    return wrapped
def send_email(address, code):
    host=os.getenv("SMTP_HOST","smtp.gmail.com"); port=int(os.getenv("SMTP_PORT","587"))
    user=os.getenv("SMTP_USER"); password=os.getenv("SMTP_PASSWORD"); sender=os.getenv("SMTP_FROM",user or "")
    if not all([host,user,password,sender]): raise RuntimeError("SMTP settings missing in .env")
    msg=EmailMessage(); msg["Subject"]="Vision Portal verification code"; msg["From"]=sender; msg["To"]=address
    msg.set_content(f"Your Vision Portal code is {code}. It expires in 5 minutes. Do not share it.")
    ctx=ssl.create_default_context()
    if port==465:
        with smtplib.SMTP_SSL(host,port,context=ctx,timeout=25) as s: s.login(user,password); s.send_message(msg)
    else:
        with smtplib.SMTP(host,port,timeout=25) as s: s.ehlo(); s.starttls(context=ctx); s.ehlo(); s.login(user,password); s.send_message(msg)
def issue_otp(user, channel):
    code=f"{secrets.randbelow(1000000):06d}"
    OTP.query.filter_by(user_id=user.id,channel=channel).delete()
    row=OTP(user_id=user.id,channel=channel,code_hash=generate_password_hash(code),expires_at=datetime.utcnow()+timedelta(minutes=5))
    db.session.add(row); db.session.commit()
    try: send_email(user.email,code)
    except Exception: db.session.delete(row); db.session.commit(); raise
def me(): return db.session.get(User,session["uid"]) if session.get("uid") else None
@app.context_processor
def globals_for_templates(): return {"current_user":me(),"greeting":greeting()}
@app.route("/")
def home(): return redirect(url_for("dashboard") if session.get("uid") else url_for("signin"))
@app.route("/signup",methods=["GET","POST"])
def signup():
    if request.method=="POST":
        name=request.form.get("name","").strip(); email=request.form.get("email","").strip().lower()
        password=request.form.get("password","")
        if not all([name,email,password]): flash("Complete every field.","danger")
        elif len(password)<8: flash("Password must be at least 8 characters.","danger")
        elif User.query.filter_by(email=email).first(): flash("Email already registered. Please sign in.","danger")
        else:
            u=User(name=name,email=email,password_hash=generate_password_hash(password)); db.session.add(u); db.session.commit()
            try:
                issue_otp(u,"email")
                session["pending_uid"]=u.id; return redirect(url_for("verify_signup"))
            except Exception as e:
                db.session.delete(u); db.session.commit(); app.logger.exception("OTP delivery error"); flash(f"OTP delivery failed: {e}","danger")
    return render_template("signup.html")
@app.route("/verify-signup",methods=["GET","POST"])
def verify_signup():
    u=db.session.get(User,session.get("pending_uid")) if session.get("pending_uid") else None
    if not u: return redirect(url_for("signup"))
    if request.method=="POST":
        row = OTP.query.filter_by(user_id=u.id, channel="email").first()
        code = request.form.get("email_code", "").strip()
        if not row or row.expires_at < datetime.utcnow() or row.attempts >= 5:
            flash("Email code expired. Please request a new code.", "danger")
            return render_template("verify.html", user=u)
        if not check_password_hash(row.code_hash, code):
            row.attempts += 1
            db.session.commit()
            flash("Incorrect email code. Please try again.", "danger")
            return render_template("verify.html", user=u)
        u.email_verified = True
        db.session.delete(row)
        db.session.commit()
        session.pop("pending_uid", None)
        session["uid"] = u.id
        return redirect(url_for("dashboard"))
    return render_template("verify.html",user=u)
@app.route("/resend",methods=["POST"])
def resend():
    u=db.session.get(User,session.get("pending_uid")) if session.get("pending_uid") else None
    if not u: return redirect(url_for("signup"))
    try: issue_otp(u,"email"); flash("A new email code has been sent.","success")
    except Exception as e: flash(f"Could not resend: {e}","danger")
    return redirect(url_for("verify_signup"))
@app.route("/signin",methods=["GET","POST"])
def signin():
    if request.method=="POST":
        u=User.query.filter_by(email=request.form.get("email","").strip().lower()).first()
        if not u or not check_password_hash(u.password_hash,request.form.get("password","")): flash("Incorrect email or password.","danger")
        elif not u.email_verified: session["pending_uid"]=u.id; return redirect(url_for("verify_signup"))
        else:
            try: issue_otp(u,"email"); session["login_uid"]=u.id; return redirect(url_for("verify_login"))
            except Exception as e: flash(f"Could not send sign-in OTP: {e}","danger")
    return render_template("signin.html")
@app.route("/verify-login",methods=["GET","POST"])
def verify_login():
    u=db.session.get(User,session.get("login_uid")) if session.get("login_uid") else None
    if not u: return redirect(url_for("signin"))
    if request.method=="POST":
        row=OTP.query.filter_by(user_id=u.id,channel="email").first(); code=request.form.get("code","").strip()
        if not row or row.expires_at<datetime.utcnow() or row.attempts>=5 or not check_password_hash(row.code_hash,code):
            if row: row.attempts+=1; db.session.commit()
            flash("Invalid or expired code.","danger")
        else:
            db.session.delete(row); db.session.commit(); session.pop("login_uid",None); session["uid"]=u.id; return redirect(url_for("dashboard"))
    return render_template("verify_login.html",user=u)
@app.route("/dashboard")
@signed_in
def dashboard():
    u=me(); recent=History.query.filter_by(user_id=u.id).order_by(History.created_at.desc()).limit(5).all()
    return render_template("dashboard.html",user=u,total=History.query.filter_by(user_id=u.id).count(),recent=recent)
def store_image(fs):
    if not fs or not fs.filename or "." not in fs.filename or fs.filename.rsplit(".",1)[1].lower() not in {"jpg","jpeg","png","webp"}: raise ValueError("Choose a PNG, JPG or WEBP image.")
    ext=fs.filename.rsplit(".",1)[1].lower(); name=secure_filename(secrets.token_hex(12)+"."+ext); path=UPLOADS/name; fs.save(path)
    return "uploads/"+name,path
@app.route("/detect",methods=["GET","POST"])
@signed_in
def detect():
    if request.method=="POST":
        try:
            from vision import detect_objects
            if request.files.get("image"): rel,path=store_image(request.files["image"])
            else:
                data=request.form.get("camera_image","").split(",",1)[-1]
                if not data: raise ValueError("Upload an image or capture a webcam frame.")
                name=secrets.token_hex(12)+".jpg"; path=UPLOADS/name; path.write_bytes(base64.b64decode(data)); rel="uploads/"+name
            preds,annotated=detect_objects(str(path)); summary="; ".join(f"{x['label']} ({x['confidence']:.1%})" for x in preds) or "No objects detected."
            db.session.add(History(user_id=session["uid"],task="Object detection",image_path=rel,result_text=summary)); db.session.commit()
            return render_template("result.html",title="Object detection",image=url_for("static",filename=rel),annotated=url_for("static",filename="uploads/"+Path(annotated).name),predictions=preds,summary=summary)
        except Exception as e: app.logger.exception("Detection error"); flash(f"Detection failed: {e}","danger")
    return render_template("detect.html")
@app.route("/classify",methods=["GET","POST"])
@signed_in
def classify():
    if request.method=="POST":
        try:
            from vision import classify_image
            rel,path=store_image(request.files.get("image")); preds=classify_image(str(path))
            summary="; ".join(f"{x['label']} ({x['confidence']:.1%})" for x in preds)
            db.session.add(History(user_id=session["uid"],task="Image classification",image_path=rel,result_text=summary)); db.session.commit()
            return render_template("result.html",title="Image classification",image=url_for("static",filename=rel),annotated=None,predictions=preds,summary=summary)
        except Exception as e: app.logger.exception("Classification error"); flash(f"Classification failed: {e}","danger")
    return render_template("classify.html")
@app.route("/history")
@signed_in
def history(): return render_template("history.html",items=History.query.filter_by(user_id=session["uid"]).order_by(History.created_at.desc()).all())
@app.route("/logout",methods=["POST"])
def logout(): session.clear(); return redirect(url_for("signin"))
@app.errorhandler(413)
def too_large(e): flash("Maximum image size is 12 MB.","danger"); return redirect(request.referrer or url_for("dashboard"))
if __name__=="__main__": app.run(debug=os.getenv("FLASK_DEBUG","1")=="1")
