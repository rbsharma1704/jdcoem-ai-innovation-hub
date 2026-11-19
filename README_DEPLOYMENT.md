# JDCOEM AI Innovation Hub - Deployment Guide

**Institution:** JD College of Engineering and Management (JDCOEM)  
**Platform:** AI Innovation Hub (Python 3.9 + FastAPI + SQLite)

---

## 1. Live Public Tunnel (Instant Demo)

The live application is currently tunneled securely via Cloudflare:
- **Live Demo URL:** `https://bikes-warrior-laid-record.trycloudflare.com`

---

## 2. Permanent 24/7 Cloud Hosting Options

To run the application 24/7 on the internet without relying on your local machine, deploy it using one of the free/low-cost platforms below:

### Option A: Render.com (Recommended - 1-Click Free Hosting)

1. **Push to GitHub**:
   ```bash
   git add .
   git commit -m "Add production deployment configuration"
   # Create a repository on GitHub (e.g. jdcoem-ai-innovation-hub)
   git remote add origin https://github.com/<your-username>/jdcoem-ai-innovation-hub.git
   git branch -M main
   git push -u origin main
   ```

2. **Deploy on Render**:
   - Go to [dashboard.render.com](https://dashboard.render.com) and log in with your GitHub account.
   - Click **New +** -> **Web Service**.
   - Select your `jdcoem-ai-innovation-hub` repository.
   - Configure the service:
     - **Runtime:** `Python 3`
     - **Build Command:** `pip install -r requirements.txt`
     - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - Click **Create Web Service**.
   - Your permanent URL will be `https://jdcoem-ai-innovation-hub.onrender.com`.

---

### Option B: Railway.app

1. Go to [railway.app](https://railway.app) and sign in with GitHub.
2. Click **New Project** -> **Deploy from GitHub repo**.
3. Select this repository.
4. Railway will automatically detect the `Procfile` and deploy it instantly.
5. In project settings, click **Generate Domain** to get your permanent public HTTPS URL.

---

### Option C: Docker Container Deployment

You can build and run the Docker image anywhere (e.g., AWS ECS, DigitalOcean, Google Cloud Run):
```bash
docker build -t jdcoem-ai-hub:latest .
docker run -d -p 8000:8000 --name jdcoem-ai-hub jdcoem-ai-hub:latest
```
