"""Single-process private deployment controls; no personal-data persistence."""
import os
import secrets
import hmac
import time
from collections import deque
from threading import Lock
from flask import request, session, abort, Response

def install(app, private=None):
    private=(os.getenv("APP_PRIVATE","0")=="1") if private is None else private
    password=os.getenv("APP_PASSWORD","")
    secret=os.getenv("APP_SECRET_KEY","")
    if private and (len(password)<20 or len(secret)<32):
        raise RuntimeError("Private mode requires APP_PASSWORD >=20 and APP_SECRET_KEY >=32 characters")
    app.config.update(SECRET_KEY=secret or secrets.token_hex(32),SESSION_COOKIE_HTTPONLY=True,
                      SESSION_COOKIE_SAMESITE="Strict",SESSION_COOKIE_SECURE=private or bool(os.getenv('RENDER')),
                      PRIVATE_MODE=private)
    attempts,posts=deque(),deque()
    lock=Lock()
    def limited(queue,limit,window):
        now=time.monotonic()
        with lock:
            while queue and now-queue[0]>=window:
                queue.popleft()
            if len(queue)>=limit:
                return True
            queue.append(now)
            return False
    @app.before_request
    def guard():
        if request.path=="/health":
            return None
        if private:
            auth=request.authorization
            valid=auth and auth.type=="basic" and hmac.compare_digest((auth.username or "").encode(),b"owner") and hmac.compare_digest((auth.password or "").encode(),password.encode())
            if not valid:
                if limited(attempts,30,60):
                    abort(429)
                return Response("Private access required",401,{"WWW-Authenticate":'Basic realm="Daily Astrology", charset="UTF-8"'})
        if request.method=="POST":
            if private:
                expected=session.get("csrf","")
                supplied=request.form.get("csrf","")
                if not expected or not hmac.compare_digest(expected.encode(),supplied.encode()):
                    abort(403)
            if limited(posts,12,60):
                abort(429)
    @app.context_processor
    def token():
        if "csrf" not in session:
            session["csrf"]=secrets.token_urlsafe(32)
        return {"csrf_token":session["csrf"]}
    @app.after_request
    def headers(response):
        response.headers["Content-Security-Policy"]="default-src 'none'; img-src 'self'; style-src 'unsafe-inline'; script-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'"
        response.headers["X-Frame-Options"]="DENY"
        if private or os.getenv("RENDER"):
            response.headers["Strict-Transport-Security"]="max-age=31536000"
        return response
