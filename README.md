# Vigilant Gateway

A high-performance, resilient, asynchronous API Gateway built with **FastAPI** and **Python 3.13**. This platform is engineered to ingest transaction payloads rapidly, decouple database write operations using dedicated thread pools, and provide self-healing protection for downstream microservices via a custom **Circuit Breaker** and **Exponential Backoff Retry Engine with Jitter**.

---

## 🏗️ Architectural Overview

The gateway uses an asynchronous ingestion pattern to ensure high throughput under heavy workloads. Instead of making clients wait for third-party network calls, incoming traffic is accepted instantly, stored in a persistent queue, and processed asynchronously.

### Core Lifecycle Flow

1. **Ingestion Layer:** FastAPI endpoint receives a payment transaction, instantly runs structural validation via Pydantic schemas, generates a unique UUID tracking token, and offloads it to the storage layer.
2. **Persistence Queue:** High-speed, parameterized `sqlite3` records the transaction as `QUEUED`. The client receives a `202 HTTP_ACCEPTED` response immediately.
3. **Background Worker:** A continuous async pooling worker runs on a background lifecycle task, reading transactions using thread delegation (`asyncio.to_thread`) to prevent blockages on the primary event loop.
4. **Circuit Breaker:** Before making outbound calls, the worker validates the destination health status. If a service fails 3 consecutive times, the breaker switches to `OPEN`, immediately shielding the external system and letting our gateway queue records safely.
5. **Backoff Retry:** Failing target dependencies are automatically scheduled for retry attempts using exponential backoff math and localized random jitter factor allocation (`random.uniform(0, 1)`) to avoid synchronized server spikes.

---

## 🛠️ Tech Stack & Key Modules

* **Core Framework:** FastAPI (ASGI Engine)
* **Data Serialization & Typing:** Pydantic v2
* **Asynchronous Client Engine:** HTTPX
* **State Persistence Store:** SQLite3 (Thread-Isolated Context Execution)
* **Testing Infrastructure:** Pytest & Pytest-Asyncio

---

## 🚀 Installation & Local Setup

Follow these precise steps to get a fully working clone of this system running on your local machine.

### Prerequisites
* Python 3.11+ installed on your computer.
* Git command-line interface.

### 1. Clone the Repository
```bash
git clone [https://github.com/YOUR_USERNAME/vigilant-gateway.git](https://github.com/YOUR_USERNAME/vigilant-gateway.git)
cd vigilant-gateway

### STEP-2
2. Set Up a Virtual Environment
Create and activate an isolated development environment:
# Windows
python -m venv venv
.\venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate

3. Install Dependencies
Install all required production and automated testing modules:
pip install -r requirements.txt
pip install pytest pytest-asyncio

Running and Testing the Gateway
How to Run the Server Live
Start the FastAPI development engine directly within your active terminal environment:
fastapi dev app.py
