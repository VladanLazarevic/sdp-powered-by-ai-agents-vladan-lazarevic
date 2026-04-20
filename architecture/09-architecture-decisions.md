# Architectural Decision Records (ADR)

## ADR-001: Technology Stack for Mars Rover Simulator

**Status:** Accepted

**Context:**
The project requires a simulator for rover movements on a 2D grid. We need to establish a consistent technology stack that supports rapid development, automated testing, and "Architecture as Code" documentation.

**Decision:**
We have decided on the following technology stack:
* **Language:** Python 3.12+ for core logic implementation.
* **Framework:** PyTest for unit testing and validation of movement logic.
* **Data Storage:** In-memory state (local variables/objects) to manage rover coordinates and grid status during runtime.
* **Documentation:** PlantUML (C4 Model) for automated architectural diagrams.

**Rationale:**
Python's syntax is ideal for mathematical coordinate manipulation. Using PyTest ensures our "Kata" requirements (L, R, M commands) are always met. Since the current scope is a stateless simulation, in-memory storage is sufficient and avoids unnecessary database overhead.

**Consequences:**
* **Pros:** Minimal setup for data handling, high test coverage, and version-controlled diagrams.
* **Cons:** Requires local installation of Java and Graphviz; in-memory storage means data is lost after each simulation run.
