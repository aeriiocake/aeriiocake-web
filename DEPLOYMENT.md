# Deploying Aerii Web

This project can be hosted on any cloud platform that supports Python web apps and custom domains.

## Recommended deployment options

### 1. Render (recommended)

1. Create a new Web Service in Render.
2. Connect your GitHub repository and choose the `main` branch.
3. Either choose the Docker option or use the built-in Python environment.
4. If using the Python environment, set:
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn --bind 0.0.0.0:8000 web_app:app`
5. Deploy the service.
6. If you want a custom domain, add `aerii.com` and follow Render's DNS instructions.

### 2. Railway

1. Create a new project on Railway.
2. Connect the repo and select the Flask web app.
3. Set the start command to:
   ```bash
gunicorn --bind 0.0.0.0:8000 web_app:app
```
4. Deploy and copy the generated public URL.

### 3. Other Python-capable hosts

Any provider that supports Python web backends will work. Use the existing `Dockerfile` or set the app to start with:

```bash
gunicorn --bind 0.0.0.0:8000 web_app:app
```

## Public URL and Android wrapper

- After deployment, note the public URL such as `https://your-app.onrender.com`.
- Update `android/app/src/main/java/com/aerii.app/MainActivity.java` if the hosted URL differs.

## DNS setup for custom domains

- Create a CNAME record for `www` pointing to the platform URL, or
- Create an A record if your provider gives you an IP address.
- Add `aerii.com` to the provider settings and verify ownership.

## Google Play release

1. Deploy the Aerii web app to a public URL.
2. Open the `android/` project in Android Studio.
3. In `android/app/src/main/java/com/aerii/app/MainActivity.java`, confirm `WEB_APP_URL` points to the live site.
4. Build a signed app bundle (`.aab`).
5. Create a Google Play Console developer account.
6. Upload the signed bundle, add store listing details, and publish.

## Local testing

Run locally with:

```bash
python web_app.py
```

Then open:

```bash
http://127.0.0.1:5000
```
