## Guide Table

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Unique identifier |
| user_id | INTEGER | FOREIGN KEY (users.id), UNIQUE | Reference to user table |
| name | VARCHAR(100) | NOT NULL | Guide's display name |
| bio | TEXT | NULL | Guide's biography/description |
| languages | VARCHAR(200) | NULL | Comma-separated list of languages |
| rating | FLOAT | DEFAULT 0.0 | Average rating (0-5) |
| total_bookings | INTEGER | DEFAULT 0 | Total number of bookings |
| is_verified | BOOLEAN | DEFAULT FALSE | Admin verification status |
| hourly_rate | FLOAT | DEFAULT 500.0 | Hourly rate in INR |
| profile_image_url | VARCHAR(500) | NULL | URL to profile image |
| years_of_experience | INTEGER | DEFAULT 1 | Years of guiding experience |
| specialities | TEXT | NULL | Guide's specialities/areas of expertise |
| availability_schedule | TEXT | NULL | JSON string for availability slots |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Creation timestamp |
| updated_at | DATETIME | DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | Last update timestamp |

## Booking Table

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Unique identifier |
| guide_id | INTEGER | FOREIGN KEY (guides.id), NOT NULL | Reference to guide |
| user_id | INTEGER | FOREIGN KEY (users.id), NOT NULL | Reference to client user |
| start_time | DATETIME | NOT NULL | Booking start time |
| end_time | DATETIME | NOT NULL | Booking end time |
| duration_hours | FLOAT | DEFAULT 1.0 | Duration in hours |
| status | VARCHAR(20) | DEFAULT 'pending' | pending, confirmed, canceled, completed, rejected |
| payment_status | VARCHAR(20) | DEFAULT 'pending' | pending, paid, failed, refunded |
| amount | FLOAT | NOT NULL | Booking amount |
| currency | VARCHAR(3) | DEFAULT 'INR' | Currency code |
| notes | TEXT | NULL | Booking notes/special requests |
| meeting_point | VARCHAR(200) | NULL | GPS coordinates or address |
| cancellation_reason | TEXT | NULL | Reason for cancellation |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Creation timestamp |
| updated_at | DATETIME | DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | Last update timestamp |

## Message Table

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Unique identifier |
| sender_id | INTEGER | FOREIGN KEY (users.id), NOT NULL | Reference to sender user |
| receiver_id | INTEGER | FOREIGN KEY (users.id), NOT NULL | Reference to receiver user |
| booking_id | INTEGER | FOREIGN KEY (bookings.id), NULL | Reference to related booking |
| content | TEXT | NOT NULL | Message content |
| read_status | BOOLEAN | DEFAULT FALSE | Read status |
| message_type | VARCHAR(20) | DEFAULT 'text' | text, image, location |
| media_url | VARCHAR(500) | NULL | URL for media content |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Creation timestamp |