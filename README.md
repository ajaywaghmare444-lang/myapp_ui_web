# AI Agent Chat UI (Streamlit)

A clean, premium Streamlit chat interface for your FastAPI AI Agent backend. Built using Streamlit, Python, and custom premium CSS.

---

## Features

- 💬 Chat-style message interface with responsive layouts
- ⚙️ Configurable backend URL (saved across session reruns)
- 🎛️ Adjustable system instruction and temperature via the Sidebar panel
- 🔌 Cached connection health check to the backend (prevents lag)
- 🚀 Quick question shortcuts on the empty state screen
- 🎨 Dark premium aesthetic with radial gradients and tailored Inter typography

---

## Project Structure

```
myapp_ui_web/
├── app.py                      # Streamlit application
├── requirements.txt            # Python dependencies (Streamlit, requests)
├── index.html                  # Legacy HTML frontend (optional/reference)
├── staticwebapp.config.json    # Legacy Azure Static Web Apps config (optional)
├── .gitignore                  # Git ignore rules (configured for Python)
└── README.md                   # Setup and usage guide
```

---

## Running Locally

To run the Streamlit application on your machine, follow these steps:

### 1. Install Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

### 2. Start the App

Launch the Streamlit web server:

```bash
streamlit run app.py
```

The application will automatically open in your default browser (usually at `http://localhost:8501`).

---

## Configuring the Backend URL

Make sure your FastAPI backend is running (typically at `http://127.0.0.1:8000`). 
- Enter the URL where your FastAPI backend is hosted in the **Backend URL** input field within the sidebar.
- You can adjust the **System Instruction** and **Temperature** settings directly from the sidebar.
- The connection status badge in the sidebar will update dynamically to **Connected** or **Offline** depending on backend health.

---

## Deployment Strategies

Since Streamlit requires a running Python server process, it cannot be hosted directly on static hosting providers like Azure Static Web Apps. Choose one of the following deployment options:

### Option A: Streamlit Community Cloud (Recommended & Free)

1. Push your repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io/) and log in with GitHub.
3. Click **New app**, select your repository, branch, and set the main file path to `app.py`.
4. Click **Deploy!**

### Option B: Docker Container (For Azure App Service or Container Apps)

You can containerize the application to deploy to any cloud provider.

1. Create a `Dockerfile`:
   ```dockerfile
   FROM python:3.11-slim
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   COPY . .
   EXPOSE 8501
   ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
   ```
2. Build and push the image to a container registry (like Azure Container Registry or Docker Hub) and run it on Azure Container Apps, App Service, or AWS ECS.

---

## Backend CORS Configuration

Ensure your FastAPI backend has CORS enabled to accept requests from your deployed Streamlit frontend origin:

```python
# In backend app (e.g., app/main.py)
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-streamlit-app.streamlit.app"],  # Update this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```
