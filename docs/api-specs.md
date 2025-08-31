# Rajasthan Voice Tour Guide API Specification

## Overview
RESTful API for the Rajasthan Voice Tour Guide mobile application.

## Base URL
`http://localhost:8000/api/v1`

## Authentication
All endpoints except authentication require a valid JWT token in the Authorization header:
```
Authorization: Bearer <token>
```

## Points of Interest (POIs)

### Get Nearby POIs
Get points of interest near a specific location.

**GET** `/pois/nearby`

#### Query Parameters
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| lat | number | Yes | User latitude (-90 to 90) |
| lng | number | Yes | User longitude (-180 to 180) |
| radius_km | number | No | Search radius in kilometers (default: 5.0, min: 0.1, max: 50.0) |
| limit | integer | No | Maximum results (default: 20, max: 100) |

#### Response
```json
{
  "pois": [
    {
      "id": 1,
      "name": "Mehrangarh Fort",
      "description": "Perched on a hilltop...",
      "lat": 26.325,
      "lng": 73.0167,
      "category": "fort",
      "distance_km": 2.3,
      "address": "Mehrangarh Fort, Jodhpur...",
      "image_url": "https://example.com/image.jpg"
    }
  ],
  "total_count": 1,
  "radius_km": 5.0,
  "user_lat": 26.325,
  "user_lng": 73.0167
}
```

### Get All POIs
Get all points of interest with optional filtering.

**GET** `/pois`

#### Query Parameters
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| skip | integer | No | Number of records to skip (default: 0) |
| limit | integer | No | Maximum records to return (default: 100, max: 1000) |
| category | string | No | Filter by category |

#### Response
```json
[
  {
    "id": 1,
    "name": "Mehrangarh Fort",
    "description": "Perched on a hilltop...",
    "category": "fort",
    "lat": 26.325,
    "lng": 73.0167,
    "address": "Mehrangarh Fort, Jodhpur...",
    "opening_hours": "9:00 AM - 5:00 PM",
    "entry_fee": "₹100",
    "contact_info": "+91 291 251 3144",
    "website": "https://www.mehrangarh.org.in",
    "image_url": "https://example.com/image.jpg",
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:00:00Z"
  }
]
```

### Get POI by ID
Get a specific point of interest by ID.

**GET** `/pois/{id}`

#### Response
```json
{
  "id": 1,
  "name": "Mehrangarh Fort",
  "description": "Perched on a hilltop...",
  "category": "fort",
  "lat": 26.325,
  "lng": 73.0167,
  "address": "Mehrangarh Fort, Jodhpur...",
  "opening_hours": "9:00 AM - 5:00 PM",
  "entry_fee": "₹100",
  "contact_info": "+91 291 251 3144",
  "website": "https://www.mehrangarh.org.in",
  "image_url": "https://example.com/image.jpg",
  "created_at": "2024-01-15T10:00:00Z",
  "updated_at": "2024-01-15T10:00:00Z"
}
```

### Create POI
Create a new point of interest.

**POST** `/pois`

#### Request Body
```json
{
  "name": "New Fort",
  "description": "A beautiful new fort",
  "category": "fort",
  "lat": 26.325,
  "lng": 73.0167,
  "address": "New Address, Rajasthan",
  "opening_hours": "9:00 AM - 5:00 PM",
  "entry_fee": "₹50",
  "contact_info": "+91 1234567890",
  "website": "https://new-fort.com",
  "image_url": "https://new-fort.com/image.jpg"
}
```

#### Response
```json
{
  "id": 2,
  "name": "New Fort",
  "description": "A beautiful new fort",
  "category": "fort",
  "lat": 26.325,
  "lng": 73.0167,
  "address": "New Address, Rajasthan",
  "opening_hours": "9:00 AM - 5:00 PM",
  "entry_fee": "₹50",
  "contact_info": "+91 1234567890",
  "website": "https://new-fort.com",
  "image_url": "https://new-fort.com/image.jpg",
  "created_at": "2024-01-15T10:00:00Z",
  "updated_at": null
}
```

### Update POI
Update an existing point of interest.

**PUT** `/pois/{id}`

#### Request Body
```json
{
  "name": "Updated Fort Name",
  "description": "Updated description"
}
```

#### Response
```json
{
  "id": 2,
  "name": "Updated Fort Name",
  "description": "Updated description",
  "category": "fort",
  "lat": 26.325,
  "lng": 73.0167,
  "address": "New Address, Rajasthan",
  "opening_hours": "9:00 AM - 5:00 PM",
  "entry_fee": "₹50",
  "contact_info": "+91 1234567890",
  "website": "https://new-fort.com",
  "image_url": "https://new-fort.com/image.jpg",
  "created_at": "2024-01-15T10:00:00Z",
  "updated_at": "2024-01-15T11:00:00Z"
}
```

### Delete POI
Delete a point of interest.

**DELETE** `/pois/{id}`

#### Response
```
204 No Content
```

## Guide Endpoints

### GET /guides
Get list of guides

**Parameters:**
- `skip` (integer, optional): Skip records (default: 0)
- `limit` (integer, optional): Limit records (default: 100)
- `verified_only` (boolean, optional): Show only verified guides (default: true)

**Response:**
```json
{
  "guides": [
    {
      "id": 1,
      "user_id": 1,
      "name": "Rajesh Sharma",
      "bio": "Local guide with 10 years experience in Rajasthan tourism",
      "languages": "English,Hindi,German",
      "rating": 4.8,
      "total_bookings": 125,
      "is_verified": true,
      "hourly_rate": 500.0,
      "profile_image_url": "https://example.com/guide1.jpg",
      "years_of_experience": 10,
      "specialities": "Fort Tours, Wildlife, Cultural Heritage",
      "availability_schedule": "{\"monday\": [\"09:00-17:00\"], \"tuesday\": [\"09:00-17:00\"]}",
      "created_at": "2024-01-15T10:00:00Z",
      "updated_at": "2024-01-15T10:00:00Z"
    }
  ],
  "total": 1
}
```

### GET /guides/{guide_id}
Get guide by ID

**Response:**
```json
{
  "id": 1,
  "user_id": 1,
  "name": "Rajesh Sharma",
  "bio": "Local guide with 10 years experience in Rajasthan tourism",
  "languages": "English,Hindi,German",
  "rating": 4.8,
  "total_bookings": 125,
  "is_verified": true,
  "hourly_rate": 500.0,
  "profile_image_url": "https://example.com/guide1.jpg",
  "years_of_experience": 10,
  "specialities": "Fort Tours, Wildlife, Cultural Heritage",
  "availability_schedule": "{\"monday\": [\"09:00-17:00\"], \"tuesday\": [\"09:00-17:00\"]}",
  "created_at": "2024-01-15T10:00:00Z",
  "updated_at": "2024-01-15T10:00:00Z",
  "user": {
    "id": 1,
    "username": "rajesh",
    "email": "rajesh@example.com"
  }
}
```

### POST /guides
Create a new guide profile

**Request Body:**
```json
{
  "user_id": 1,
  "name": "Rajesh Sharma",
  "bio": "Local guide with 10 years experience in Rajasthan tourism",
  "languages": "English,Hindi,German",
  "hourly_rate": 500.0,
  "years_of_experience": 10,
  "specialities": "Fort Tours, Wildlife, Cultural Heritage"
}
```

### PUT /guides/{guide_id}
Update guide profile

### DELETE /guides/{guide_id}
Delete guide profile

### POST /guides/{guide_id}/verify
Verify a guide (admin only)

## Booking Endpoints

### GET /bookings
Get user\'s bookings

**Parameters:**
- `status` (string, optional): Filter by status

### GET /bookings/{booking_id}
Get booking by ID

### POST /bookings
Create a new booking

**Request Body:**
```json
{
  "guide_id": 1,
  "user_id": 2,
  "start_time": "2024-02-01T10:00:00Z",
  "end_time": "2024-02-01T12:00:00Z",
  "duration_hours": 2.0,
  "amount": 1000.0,
  "currency": "INR",
  "notes": "Please meet at the main entrance",
  "meeting_point": "Mehrangarh Fort Main Entrance"
}
```

### PUT /bookings/{booking_id}
Update booking

### POST /bookings/{booking_id}/confirm
Confirm a booking (guide action)

### POST /bookings/{booking_id}/cancel
Cancel a booking

### POST /bookings/{booking_id}/complete
Complete a booking (guide action)

### GET /bookings/upcoming
Get upcoming bookings

## Message Endpoints

### GET /messages
Get messages

**Parameters:**
- `sender_id` (integer, optional): Filter by sender
- `receiver_id` (integer, optional): Filter by receiver
- `booking_id` (integer, optional): Filter by booking

### POST /messages
Create a new message

**Request Body:**
```json
{
  "receiver_id": 2,
  "booking_id": 1,
  "content": "Hello, looking forward to our tour!",
  "message_type": "text"
}
```

### PUT /messages/{message_id}
Update message

### POST /messages/{message_id}/read
Mark message as read

### GET /messages/unread-count
Get count of unread messages
