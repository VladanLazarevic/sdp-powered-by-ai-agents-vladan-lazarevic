# Mars Rover API - Usage Examples

## Running the Server

```bash
# Start the Flask server
python src/main.py
```

The server will start on `http://localhost:5000`

---

## Example 1: Successful Mission (HTTP 201)

**Description**: Rover starts at (1, 2) facing North, executes a path, and ends at (1, 3) facing North.

```bash
curl -X POST http://localhost:5000/v1/missions \
  -H "Content-Type: application/json" \
  -d '{
    "plateau": {
      "width": 5,
      "height": 5,
      "obstacles": []
    },
    "start": {
      "x": 1,
      "y": 2,
      "direction": "N"
    },
    "commands": ["L", "M", "L", "M", "L", "M", "L", "M", "M"]
  }'
```

**Expected Response** (HTTP 201):
```json
{
  "mission_id": "550e8400-e29b-41d4-a716-446655440000",
  "final_position": {
    "x": 1,
    "y": 3,
    "direction": "N"
  },
  "blocked_commands": []
}
```

---

## Example 2: Mission with Boundary Blocking (HTTP 201)

**Description**: Rover at edge tries to move out of bounds, command is blocked.

```bash
curl -X POST http://localhost:5000/v1/missions \
  -H "Content-Type: application/json" \
  -d '{
    "plateau": {
      "width": 5,
      "height": 5,
      "obstacles": []
    },
    "start": {
      "x": 4,
      "y": 4,
      "direction": "N"
    },
    "commands": ["M"]
  }'
```

**Expected Response** (HTTP 201):
```json
{
  "mission_id": "550e8400-e29b-41d4-a716-446655440001",
  "final_position": {
    "x": 4,
    "y": 4,
    "direction": "N"
  },
  "blocked_commands": [
    {
      "index": 0,
      "command": "M",
      "reason": "boundary"
    }
  ]
}
```

---

## Example 3: Mission with Obstacle Blocking (HTTP 201)

**Description**: Rover encounters an obstacle and cannot move forward.

```bash
curl -X POST http://localhost:5000/v1/missions \
  -H "Content-Type: application/json" \
  -d '{
    "plateau": {
      "width": 5,
      "height": 5,
      "obstacles": [[1, 2]]
    },
    "start": {
      "x": 1,
      "y": 1,
      "direction": "N"
    },
    "commands": ["M"]
  }'
```

**Expected Response** (HTTP 201):
```json
{
  "mission_id": "550e8400-e29b-41d4-a716-446655440002",
  "final_position": {
    "x": 1,
    "y": 1,
    "direction": "N"
  },
  "blocked_commands": [
    {
      "index": 0,
      "command": "M",
      "reason": "obstacle"
    }
  ]
}
```

---

## Example 4: Invalid Plateau Dimensions (HTTP 400)

**Description**: Request with invalid plateau dimensions (width = 0).

```bash
curl -X POST http://localhost:5000/v1/missions \
  -H "Content-Type: application/json" \
  -d '{
    "plateau": {
      "width": 0,
      "height": 5,
      "obstacles": []
    },
    "start": {
      "x": 1,
      "y": 2,
      "direction": "N"
    },
    "commands": ["M"]
  }'
```

**Expected Response** (HTTP 400):
```json
{
  "error": "InvalidPlateauError",
  "message": "Plateau dimensions must be greater than zero"
}
```

---

## Example 5: Invalid Direction (HTTP 400)

**Description**: Request with invalid starting direction.

```bash
curl -X POST http://localhost:5000/v1/missions \
  -H "Content-Type: application/json" \
  -d '{
    "plateau": {
      "width": 5,
      "height": 5,
      "obstacles": []
    },
    "start": {
      "x": 1,
      "y": 2,
      "direction": "Z"
    },
    "commands": ["M"]
  }'
```

**Expected Response** (HTTP 400):
```json
{
  "error": "ValueError",
  "message": "'Z' is not a valid Direction"
}
```

---

## Testing with Pretty Output

Add `| jq` to format JSON responses:

```bash
curl -X POST http://localhost:5000/v1/missions \
  -H "Content-Type: application/json" \
  -d '{"plateau":{"width":5,"height":5,"obstacles":[]},"start":{"x":1,"y":2,"direction":"N"},"commands":["L","M","L","M","L","M","L","M","M"]}' \
  | jq
```
