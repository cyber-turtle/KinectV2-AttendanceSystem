# Smart Attendance System Using Facial Recognition

This project is an AI-powered attendance tracking solution using facial recognition technology enhanced with Microsoft Kinect sensors. It automates attendance marking, provides real-time analytics, and ensures security through multi-modal biometric validation.

## 🚀 Quick Start

1. **Clone the repository**
2. **Install dependencies**: `pip install -r requirements.txt`
3. **Setup Environment**:
   - Copy `.env.example` to `.env`
   - Generate a `SECRET_KEY` and add it to `.env`
4. **Initialize Database**: The system will automatically create `database.db` on first run.

## 📁 Project Structure

- `app/main.py`: Main entry point / Flask server
- `app/recognizer.py`: Core facial recognition logic
- `app/liveness.py`: Anti-spoofing modules
- `app/db.py`: Database operations
- `app/utils.py`: Utility functions

# Database Schema

## users

| Column     | Type      | Notes                      |
| ---------- | --------- | -------------------------- |
| id         | INTEGER   | Primary Key                |
| username   | TEXT      | Not Null                   |
| password   | TEXT      | Not Null                   |
| role       | TEXT      | Not Null                   |
| created_at | TIMESTAMP | Default: CURRENT_TIMESTAMP |

## students

| Column        | Type    | Notes              |
| ------------- | ------- | ------------------ |
| id            | INTEGER | Primary Key        |
| user_id       | INTEGER | Foreign Key: users |
| name          | TEXT    | Not Null           |
| matric_number | TEXT    | Not Null           |
| department    | TEXT    |                    |
| email         | TEXT    |                    |
| phone         | TEXT    |                    |
| face_encoding | BLOB    |                    |

## lecturers

| Column        | Type    | Notes              |
| ------------- | ------- | ------------------ |
| id            | INTEGER | Primary Key        |
| user_id       | INTEGER | Foreign Key: users |
| name          | TEXT    | Not Null           |
| staff_id      | TEXT    |                    |
| department    | TEXT    |                    |
| email         | TEXT    |                    |
| phone         | TEXT    |                    |
| face_encoding | BLOB    |                    |

## courses

| Column     | Type      | Notes                      |
| ---------- | --------- | -------------------------- |
| id         | INTEGER   | Primary Key                |
| code       | TEXT      | Not Null                   |
| title      | TEXT      | Not Null                   |
| department | TEXT      |                            |
| created_at | TIMESTAMP | Default: CURRENT_TIMESTAMP |

## lectures

| Column      | Type      | Notes                      |
| ----------- | --------- | -------------------------- |
| id          | INTEGER   | Primary Key                |
| course_id   | INTEGER   | Foreign Key: courses       |
| lecturer_id | INTEGER   | Foreign Key: lecturers     |
| start_time  | TIMESTAMP | Not Null                   |
| duration    | INTEGER   | Not Null                   |
| room        | TEXT      |                            |
| is_active   | BOOLEAN   | Default: 1                 |
| created_at  | TIMESTAMP | Default: CURRENT_TIMESTAMP |
| end_time    | TIMESTAMP |                            |

## attendance

| Column     | Type      | Notes                      |
| ---------- | --------- | -------------------------- |
| id         | INTEGER   | Primary Key                |
| student_id | INTEGER   | Foreign Key: students      |
| lecture_id | INTEGER   | Foreign Key: lectures      |
| timestamp  | TIMESTAMP | Default: CURRENT_TIMESTAMP |
| is_late    | BOOLEAN   | Default: 0                 |
| confidence | REAL      | Default: 0.0               |

## lecturer_courses

| Column      | Type    | Notes                  |
| ----------- | ------- | ---------------------- |
| lecturer_id | INTEGER | Foreign Key: lecturers |
| course_id   | INTEGER | Foreign Key: courses   |

## student_courses

| Column     | Type    | Notes                 |
| ---------- | ------- | --------------------- |
| student_id | INTEGER | Foreign Key: students |
| course_id  | INTEGER | Foreign Key: courses  |

## notifications

| Column     | Type      | Notes                      |
| ---------- | --------- | -------------------------- |
| id         | INTEGER   | Primary Key                |
| user_id    | INTEGER   | Foreign Key: users         |
| message    | TEXT      | Not Null                   |
| type       | TEXT      |                            |
| related_id | INTEGER   |                            |
| timestamp  | TIMESTAMP | Default: CURRENT_TIMESTAMP |
| is_read    | BOOLEAN   | Default: 0                 |

## user_preferences

| Column        | Type    | Notes              |
| ------------- | ------- | ------------------ |
| user_id       | INTEGER | Foreign Key: users |
| setting_key   | TEXT    |                    |
| setting_value | TEXT    |                    |

## system_settings

| Column        | Type | Notes       |
| ------------- | ---- | ----------- |
| setting_key   | TEXT | Primary Key |
| setting_value | TEXT |             |
| description   | TEXT |             |

## settings

| Column | Type | Notes       |
| ------ | ---- | ----------- |
| key    | TEXT | Primary Key |
| value  | TEXT |             |

## system_logs

| Column    | Type      | Notes                      |
| --------- | --------- | -------------------------- |
| id        | INTEGER   | Primary Key                |
| timestamp | TIMESTAMP | Default: CURRENT_TIMESTAMP |
| level     | TEXT      | Default: 'INFO'            |
| message   | TEXT      | Not Null                   |
