# 1. Base image - using a lightweight Python version
FROM python:3.12-slim

# 2. Set the working directory inside the container
WORKDIR /app

# 3. Install dependencies
# Copy requirements.txt first to leverage Docker layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy the rest of the application code and tests
COPY . .

# 5. Default command to run the test suite
CMD ["pytest", "tests/"]
