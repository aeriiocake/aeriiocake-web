# Deploying Aeriiocake Web

This project can be hosted on any cloud platform that supports Python web apps and custom domains.

## Recommended deployment options

### 1. Heroku

1. Install the Heroku CLI.
2. In the project directory:
   ```bash
   heroku create aeriiocake-web
   git add .
   git commit -m "Deploy Aeriiocake web"
   git push heroku main
   ```
3. Add your custom domain:
   ```bash
   heroku domains:add aeriiocake.com
   ```
4. Point your DNS A record or CNAME to the Heroku DNS target.

### 2. Render

1. Create a new Web Service.
2. Choose `Dockerfile` or `Python` environment.
3. Set the build command to:
   ```bash
   pip install -r requirements.txt
   ```
4. Set the start command to:
   ```bash
   gunicorn --bind 0.0.0.0:8000 web_app:app
   ```
5. Add `aeriiocake.com` as a custom domain and update DNS.

### 3. Vercel / Netlify / Cloudflare Pages

These platforms prefer static sites or serverless functions. For a Flask app, use a platform that supports full Python backends such as Render or Heroku.

## DNS setup

- Create an `A` record pointing `@` to the host provider IP, or
- Create a `CNAME` record pointing `www` to the platform's domain.
- Add `aeriiocake.com` as a custom domain in your hosting provider.

## Local testing

Run locally with:

```bash
python web_app.py
```

Then open:

```bash
http://127.0.0.1:5000
```
