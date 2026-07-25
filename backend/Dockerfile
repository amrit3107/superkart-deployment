# Use a minimal base image with Python 3.9 installed
FROM python:3.9-slim

# Set the working directory inside the container to /app
WORKDIR /app

# Copy the dependency file first so Docker can cache the pip install layer
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# Copy the application code and the serialized model
COPY . .

# Expose the port the Flask app listens on
EXPOSE 7860

# Define the command to run the Flask app
CMD ["python", "app.py"]
