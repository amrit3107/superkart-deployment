# Use a minimal base image with Python 3.9 installed
FROM python:3.9-slim

# Set the working directory inside the container to /app
WORKDIR /app

# Copy the dependency file first so Docker can cache the pip install layer
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# Copy the application code
COPY . .

# Expose the port Streamlit listens on
EXPOSE 8501

# Run the Streamlit app.
# XSRF and CORS protection are disabled so the app works behind the Codespaces
# port-forwarding proxy and can accept batch file uploads.
CMD ["streamlit", "run", "app.py",      "--server.port=8501",      "--server.address=0.0.0.0",      "--server.enableXsrfProtection=false",      "--server.enableCORS=false"]
