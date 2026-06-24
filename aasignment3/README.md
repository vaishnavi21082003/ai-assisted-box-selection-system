# Ecommerce Box Recommendation System

This project is a Django-based system to recommend the most suitable shipping box for an order based on product dimensions and weight.

## Purpose
- Store product and box details
- Evaluate orders against available boxes
- Recommend the best box that fits the order items and weight

## Proposed Project Structure

- `ecommerce_boxing/`
  - `manage.py`
  - `ecommerce_boxing/`
    - `__init__.py`
    - `settings.py`
    - `urls.py`
    - `wsgi.py`
  - `boxpicker/`
    - `__init__.py`
    - `admin.py`
    - `apps.py`
    - `models.py`
    - `views.py`
    - `urls.py`
    - `tests.py`
    - `migrations/`
- `requirements.txt`
- `README.md`

## Domain Model

- Product:
  - `name`
  - `length`, `width`, `height`
  - `weight`

- Box:
  - `name`
  - internal `length`, `width`, `height`
  - `max_weight`
  - `cost`

- Order:
  - collection of `OrderItem`
  - items reference `Product`
  - quantity

## Recommendation Logic

1. Compute total item volume and total weight.
2. Find candidate boxes where:
   - box dimensions can contain the order volume or items
   - total weight <= box max weight
3. Rank candidates by smallest volume or cost.
4. Return the best match.

## Setup Instructions

1. **Create a virtual environment** (optional but recommended)
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run migrations**:
   ```bash
   cd ecommerce_boxing
   python manage.py migrate
   ```

4. **Create a superuser** (for admin access):
   ```bash
   python manage.py createsuperuser
   ```

5. **Load sample data** (use the admin or scripts):
   - Access Django admin at `http://localhost:8000/admin/`
   - Add some `Product` and `Box` entries manually

6. **Run the server**:
   ```bash
   python manage.py runserver
   ```

## API Endpoints

### 1. Create an Order and Get Box Recommendation
**POST** `/orders/`

**Request body** (JSON):
```json
{
  "items": [
    {"product_id": 1, "quantity": 2},
    {"product_id": 2, "quantity": 1}
  ]
}
```

**Example with curl**:
```bash
curl -X POST http://localhost:8000/orders/ \
  -H "Content-Type: application/json" \
  -d '{"items": [{"product_id": 1, "quantity": 2}]}'
```

**Response**:
```json
{
  "order_id": 5,
  "box": {
    "id": 1,
    "name": "Small Box",
    "inner_length": "10.00",
    "inner_width": "10.00",
    "inner_height": "10.00",
    "max_weight": "5.00",
    "cost": "2.00"
  },
  "reason": "Selected smallest box by volume and cost that fits the order weight and volume."
}
```

### 2. Get Box Recommendation for an Existing Order
**GET** `/recommendation/?order_id=<order_id>`

**Example with curl**:
```bash
curl http://localhost:8000/recommendation/?order_id=5
```

**Response**:
```json
{
  "box": {
    "id": 1,
    "name": "Small Box",
    "inner_length": "10.00",
    "inner_width": "10.00",
    "inner_height": "10.00",
    "max_weight": "5.00",
    "cost": "2.00"
  },
  "reason": "Selected smallest box by volume and cost that fits the order weight and volume."
}
```

## Running Tests

```bash
cd ecommerce_boxing
python manage.py test boxpicker
```

## Key Features

- Simple box recommendation based on total order weight and volume
- Validates all product IDs before creating an order
- Returns JSON responses with box details and reasoning
- Admin interface for managing products, boxes, and orders
- Full test coverage for recommendation logic and order creation
