# Final Test Answers

Below are detailed answers to the theoretical questions regarding the Architecture and System Design of the FPT Customer Chatbot API project.

---

### 1. Database Design: Why did you choose this table structure? What are the trade-offs of using foreign keys for user_id?

**Reasoning for the Table Structure:**
The current table structure (`Users`, `Tickets`, `Bookings`, `Conversations`) is designed based on **Database Normalization** principles. Clearly separating the entities provides the following benefits:
- **Avoids Data Redundancy:** User information is only stored once; other tables simply reference it.
- **Scalability:** It is very easy to add new features or tables in the future (e.g., adding a `Payments` table linked to `Bookings`, or a `Messages` table linked to `Conversations`).

**Trade-offs of using Foreign Keys for `user_id`:**
- **Pros:** Ensures **Referential Integrity** at the database level. A Ticket or Booking cannot belong to a non-existent User. Foreign keys also support automatic cleanup mechanisms (e.g., `ON DELETE CASCADE`), preventing orphaned data.
- **Cons:** 
  - Adds performance overhead during `INSERT` or `UPDATE` operations, as the database must constantly check the `Users` table to verify the foreign key constraint.
  - Creates difficulties when scaling the system into Microservices or implementing Database Sharding. Strict constraints between tables make it complex to split the `Users` table into a separate, isolated database later on.

---

### 2. Authentication: Explain the JWT token flow. What are the security considerations for token storage on the client side?

**JWT Token Flow:**
1. **Login:** The client sends login credentials (email, password) via the `/login` API. The server queries the DB, hashes the incoming password using `bcrypt`, and compares it.
2. **Token Generation:** If valid, the server creates a JWT consisting of 3 parts (Header, Payload containing `sub` & `exp`, and Signature). The Signature is cryptographically signed using a secure `SECRET_KEY` on the server.
3. **Token Usage:** The server returns the JWT to the client. For subsequent protected API calls, the client attaches this token to the HTTP header: `Authorization: Bearer <token>`.
4. **Validation:** The FastAPI Middleware/Dependency (`get_current_user`) intercepts the token and verifies the signature. If valid and unexpired, the request is allowed to proceed.

**Security Considerations for Client Storage:**
- **Never store in LocalStorage/SessionStorage:** These locations are highly vulnerable to **XSS (Cross-Site Scripting)** attacks. Any malicious JavaScript injected into the browser can easily steal the token.
- **Best Practice:** JWTs should be stored in **HttpOnly Secure Cookies**. This type of cookie prevents JavaScript from accessing the token (mitigating XSS) and is automatically attached to HTTP requests. This must be combined with the `SameSite=Strict` or `Lax` attribute to prevent **CSRF (Cross-Site Request Forgery)** attacks.
- Additionally, Access Tokens should be short-lived, paired with a secure Refresh Token mechanism.

---

### 3. API Design: Why use UUIDs for ticket_id/booking_id instead of auto-increment IDs? What are the pros and cons?

**Why use UUIDs instead of Auto-increment IDs?**
We use UUIDs instead of sequential IDs for public-facing resources (like Tickets and Bookings) primarily for security, distributed system compatibility, and business privacy.

**Pros:**
- **Security & Hiding Business Scale:** If auto-increment IDs are used, a user creating a ticket with ID `100` and another tomorrow with ID `150` immediately knows the system processes exactly 50 tickets a day. UUIDs (e.g., `c4a76...`) make resource IDs unpredictable, effectively preventing **ID Enumeration** and **Insecure Direct Object Reference (IDOR)** attacks.
- **Ideal for Distributed Systems & AI Agents:** In our LangGraph Multi-Agent system, the AI Core can independently generate a `ticket_id` via UUID immediately in memory without needing to query a central database to "ask" for the next available ID.

**Cons:**
- **Storage & Indexing Overhead:** A UUID is 128-bit (often stored as a 36-character string), consuming 4 times more space than a standard 32-bit Integer.
- **B-Tree Fragmentation:** Because UUID v4 is entirely random, rows are inserted non-sequentially. This significantly degrades the performance of B-Tree indexing and search operations in traditional RDBMS (like MySQL or PostgreSQL).

---

### 4. Error Handling: How would you implement rate limiting for the API? What HTTP status code would you return?

**Implementation Approach:**
- **Architecture:** I would implement a FastAPI Middleware or Dependency coupled with **Redis** (an in-memory data store) to handle counting, due to its ultra-fast read/write speeds and native TTL (Time To Live) support.
- **Algorithm:** I would utilize algorithms like **Sliding Window Log** or **Token Bucket**. For every incoming request, the system uses the user's IP or JWT `user_id` as a Redis Key and increments the count. If the count exceeds the threshold (e.g., 100 requests / minute), the request is blocked.
- **Libraries:** Ready-to-use libraries like `slowapi` can be integrated efficiently.

**HTTP Status Code:**
- When a user exceeds the limit, the API should throw an `HTTPException` returning **`429 Too Many Requests`**.
- As a best practice, the response should include a `Retry-After: <seconds>` header to inform the client exactly when they are allowed to send the next request.

---

### 5. Integration: Describe how you would deploy this API with the AI Core in a production environment. Consider: containerization, scaling, monitoring.

To deploy the FastAPI Backend and AI Core to production, I would design the architecture as follows:

**1. Containerization:**
- Package the entire application using **Docker**. Separate them into distinct containers:
  - `fastapi-backend`: Running via Gunicorn with Uvicorn workers.
  - `redis`: Acting as a cache layer and Rate Limiting store.
  - `postgres` (or similar DB): For production data persistence (replacing local SQLite).
- Use `docker-compose.yml` to orchestrate these containers within a secure internal network.

**2. Scaling:**
- **Decoupling Backend and AI Workers:** Standard CRUD API tasks are highly lightweight, whereas invoking AI models (LangGraph, FAISS) is CPU/RAM intensive and slow. Running them in the same process would cause the AI to block other fast HTTP requests.
- **Solution:** Implement an **Asynchronous Task Queue** (e.g., **Celery** + **RabbitMQ**). FastAPI simply receives the chat prompt, pushes it to the Queue, and returns a `202 Accepted`. A fleet of dedicated AI Worker containers will pull tasks from the queue and perform the heavy inference.
- **Horizontal Scaling:** When traffic spikes, utilize Kubernetes (K8s) Horizontal Pod Autoscaler (HPA) to automatically spin up more FastAPI Pods behind an Ingress Load Balancer (like Nginx).

**3. Monitoring:**
- **Metrics:** Deploy **Prometheus** to scrape system metrics (API response times, AI model RAM usage, error rates).
- **Dashboards:** Use **Grafana** to visualize these metrics and trigger Alerts if API latency exceeds 500ms.
- **Logging & AI Observability:** Stream all system logs to ElasticSearch (ELK Stack). Additionally, integrate **LangSmith** (or a similar LLM observability tool) into the AI Core to monitor agent reasoning traces, token costs, and response accuracy in real-time.
