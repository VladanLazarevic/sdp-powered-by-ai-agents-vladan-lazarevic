# Infrastructure Domain — User Stories

---

## [INFRA-STORY-1] Deploy Full Stack via Docker

**Original Story**: AS A Developer I WANT all application components containerised in Docker with proper dependency installation, test execution, and environment variable injection SO THAT the full stack runs repeatably in any environment without manual setup.

---

### Backend Sub-story: INFRA-BE-1.1

**Title**: Implement application entry point for Docker container
**Traceability**: Architecture Section 7.1 (Local Docker deployment)

**Scenario**: INFRA-BE-1.1-S1

```
GIVEN the application has a main entry point (e.g. main.py or app.py)
WHEN the entry point is executed inside the Docker container
THEN the application starts successfully
  AND all dependencies are available
  AND no import errors occur
```

**Scenario**: INFRA-BE-1.1-S2

```
GIVEN the application reads environment variables for configuration
WHEN the container is started with environment variables
THEN the application uses the provided configuration values
  AND no hardcoded values are used
```

---

### Infrastructure Sub-story: INFRA-INFRA-1.1

**Title**: Create Dockerfile with multi-stage build for production and testing
**Traceability**: Architecture Section 7.1 (Local Docker deployment)

**Scenario**: INFRA-INFRA-1.1-S1

```
GIVEN the Dockerfile defines a base stage with Python 3.12
  AND requirements.txt is copied and dependencies are installed
WHEN docker build -t mars-rover . is executed
THEN the build completes successfully
  AND all dependencies from requirements.txt are installed
  AND the image size is optimised (no unnecessary files)
```

**Scenario**: INFRA-INFRA-1.1-S2

```
GIVEN the Dockerfile copies application code to /app directory
WHEN docker run mars-rover python -m pytest tests/ is executed
THEN pytest discovers all test files
  AND all tests run successfully
  AND the container exits with code 0
```

**Scenario**: INFRA-INFRA-1.1-S3

```
GIVEN the Dockerfile sets WORKDIR to /app
WHEN docker run mars-rover ls -la is executed
THEN the application code is present in /app
  AND all Python modules are importable
```

---

### Infrastructure Sub-story: INFRA-INFRA-1.2

**Title**: Configure pytest execution inside Docker container
**Traceability**: Architecture Section 8.3 (Test execution in Docker)

**Scenario**: INFRA-INFRA-1.2-S1

```
GIVEN the Docker container includes pytest and all test dependencies
WHEN docker run mars-rover pytest tests/ -v is executed
THEN pytest discovers all test files in tests/ directory
  AND test names are displayed in verbose output
  AND all tests pass
  AND the container exits with code 0
```

**Scenario**: INFRA-INFRA-1.2-S2

```
GIVEN pytest is configured with coverage reporting
WHEN docker run mars-rover pytest tests/ --cov=. is executed
THEN pytest runs with coverage measurement
  AND coverage report is displayed in stdout
  AND coverage data is generated
```

**Scenario**: INFRA-INFRA-1.2-S3

```
GIVEN a test fails inside the Docker container
WHEN docker run mars-rover pytest tests/ is executed
THEN pytest displays the failure details
  AND the container exits with non-zero code
  AND the failure is visible in docker logs
```

---

### Infrastructure Sub-story: INFRA-INFRA-1.3

**Title**: Configure environment variable injection for Docker container
**Traceability**: Architecture Section 8.4 (Configuration Management — environment variables)

**Scenario**: INFRA-INFRA-1.3-S1

```
GIVEN the application requires environment variables: LOG_LEVEL, STORAGE_PATH
WHEN docker run -e LOG_LEVEL=DEBUG -e STORAGE_PATH=/data mars-rover is executed
THEN the application reads the environment variables
  AND uses the provided values for configuration
  AND no default values are used when environment variables are set
```

**Scenario**: INFRA-INFRA-1.3-S2

```
GIVEN the Dockerfile defines default environment variables
WHEN docker run mars-rover (without -e flags) is executed
THEN the application uses the default values from the Dockerfile
  AND the application starts successfully
```

**Scenario**: INFRA-INFRA-1.3-S3

```
GIVEN a .env file contains environment variables
WHEN docker run --env-file .env mars-rover is executed
THEN all environment variables from .env are loaded
  AND the application uses the values from .env
```

---

### Infrastructure Sub-story: INFRA-INFRA-1.4

**Title**: Verify correct dependency installation in Docker container
**Traceability**: Architecture Section 7.1 (Local Docker deployment — dependency management)

**Scenario**: INFRA-INFRA-1.4-S1

```
GIVEN requirements.txt lists all Python dependencies
WHEN docker build -t mars-rover . is executed
THEN all dependencies are installed successfully
  AND no dependency conflicts occur
  AND the build completes without errors
```

**Scenario**: INFRA-INFRA-1.4-S2

```
GIVEN the Docker container is built
WHEN docker run mars-rover pip list is executed
THEN all dependencies from requirements.txt are present
  AND the versions match the requirements specification
```

**Scenario**: INFRA-INFRA-1.4-S3

```
GIVEN the application imports all required modules
WHEN docker run mars-rover python -c "import <module>" is executed for each module
THEN all imports succeed
  AND no ModuleNotFoundError is raised
```

---

### Frontend Sub-story: INFRA-FE-1.1

**Title**: Document Docker build and run commands
**Traceability**: Architecture Section 7.1 (Local Docker deployment)

**Scenario**: INFRA-FE-1.1-S1

```
GIVEN the project README documents Docker usage
WHEN a developer follows the build instructions
THEN docker build -t mars-rover . completes successfully
  AND the developer can run tests with docker run mars-rover pytest tests/
```

**Scenario**: INFRA-FE-1.1-S2

```
GIVEN the project README documents environment variable configuration
WHEN a developer runs docker run -e LOG_LEVEL=DEBUG mars-rover
THEN the application uses the DEBUG log level
  AND the developer can see detailed logs in docker logs output
```

**Scenario**: INFRA-FE-1.1-S3

```
GIVEN the project README documents volume mounting for persistence
WHEN a developer runs docker run -v $(pwd)/data:/data mars-rover
THEN mission files persist in the local ./data directory
  AND the developer can inspect mission files on the host system
```
