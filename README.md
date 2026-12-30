# Inventory Request and Allocation

A full-stack assignment implementation using Angular 17+, Django REST Framework and PostgreSQL. It supports employee requests, administrator inventory management, approvals/rejections, cancellation and stock-safe allocation.

## Features

- JWT login and backend role enforcement (`employee` / `admin`).
- Employees see active inventory only, create requests and see/cancel only their own requests.
- Admins create/edit/deactivate inventory, view all requests, filter/search and approve/reject pending requests.
- Dashboard totals: total, pending, approved and low-stock item count (active items with fewer than five units).
- Stock is deducted only on approval and restored only when an approved request is cancelled.
- Approval and cancellation use database transactions and row locks. Repeated state-changing actions are rejected, and insufficient-stock approval leaves the request pending.
- Angular reactive forms and frontend/backend validation.

## Requirements

- Python 3.10+
- Node.js 18.13+ and npm
- PostgreSQL 14+

## 1. Start PostgreSQL

From the project root:

```bash
docker compose up -d db
```

Alternatively, use an existing PostgreSQL server and update the database settings in `backend/.env.example` / environment variables.

## 2. Start the backend

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Set environment variables (or copy `.env.example` to `.env` and export/load them; Django settings read process environment variables). For the local Docker database, defaults already match the compose file.

```bash
python manage.py makemigrations core
python manage.py migrate
python manage.py shell < create_demo_users.py
python manage.py runserver
```

Backend: `http://localhost:8000`

Demo logins:

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `Admin@123` |
| Employee | `employee` | `Employee@123` |

**Change demo passwords before deployment or sharing publicly.** The sample secret key and database credentials are for local development only.

## 3. Start the Angular frontend

Open a second terminal:

```bash
cd frontend
npm install
npm start
```

Open `http://localhost:4200`. The API base URL is configured in `src/app/api.service.ts` as `http://localhost:8000/api`.

## API overview

All endpoints except login require a JWT access token in `Authorization: Bearer <token>`.

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/api/auth/login/` | Public | Obtain access and refresh tokens |
| GET | `/api/me/` | Authenticated | Current user profile and role |
| GET | `/api/items/` | Authenticated | List inventory (employees see active items only) |
| POST | `/api/items/` | Admin | Add inventory item |
| PATCH | `/api/items/{id}/` | Admin | Edit item / stock / active flag |
| GET | `/api/requests/` | Authenticated | Employee's own requests or all requests for admin |
| POST | `/api/requests/` | Employee | Create an item request |
| POST | `/api/requests/{id}/approve/` | Admin | Approve and deduct stock atomically |
| POST | `/api/requests/{id}/reject/` | Admin | Reject pending request |
| POST | `/api/requests/{id}/cancel/` | Owning employee | Cancel pending/approved; restore approved stock |
| GET | `/api/dashboard/stats/` | Admin | Dashboard counts |

Request list supports `status`, `item`, `employee`, `search`, `ordering`, and `page` query parameters. Search checks item, employee name/username and purpose.

## Important business-rule notes

1. A pending request does not reserve or deduct stock.
2. Stock is checked again under a database row lock when an admin approves.
3. If stock is insufficient or the item is inactive, approval returns an error and the request remains pending.
4. Approved cancellation restores exactly the allocated quantity within the same transaction as the status change.
5. Only pending requests can be approved/rejected; rejected/cancelled are final.
6. Low stock means an active item has `available_quantity < 5` (zero is low stock).

## Suggested manual test cases

1. Login as employee; request 7 units of an item with 10 available. Stock should remain 10 while pending.
2. Create another pending request for 5 units. Approve the first request; stock should become 3.
3. Attempt to approve the second request; expect HTTP 409 and it must remain Pending.
4. Cancel the first approved request as its owner; stock should return to 10.
5. Approve the second request; stock should become 5.
6. Login as another employee and confirm the first employee's requests are not visible or cancellable.
7. Try quantity 0, negative quantity, inactive item request and repeated approval/cancellation; all must be rejected.

## Notes / limitations

- The UI is intentionally compact and assignment-focused. Add pagination controls or a richer design if required by the evaluator; the backend uses DRF pagination.
- For production, configure a restrictive CORS origin list, HTTPS, secure secret management, proper password policies, audit logging and automated tests.
- Unit tests are optional in the assignment; the manual scenarios above cover the critical stock consistency rules.
