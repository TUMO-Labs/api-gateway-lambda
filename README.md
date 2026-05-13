# API Gateway + Lambda Tasks

Base URL: `https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev`

---

## Task 1 — Hello Lambda
**GET** `/hello`
```bash
curl https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/hello
```
```json
{"message": "Hello from Lambda", "method": "GET"}
```

---

## Task 2 — Hello with Name (Query Parameter)
**GET** `/hello?name=Anna`
```bash
curl "https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/hello?name=Anna"
```
```json
{"message": "Hello Anna"}
```

---

## Task 3 — User Greeting (Path Parameter)
**GET** `/users/{username}`
```bash
curl https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/users/aram
```
```json
{"message": "Hello aram"}
```

---

## Task 4 — Calculator
**GET** `/calculate?a=10&b=5&operation=add|subtract|multiply|divide`
```bash
curl "https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/calculate?a=10&b=5&operation=add"
curl "https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/calculate?a=10&b=5&operation=multiply"
curl "https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/calculate?a=10&b=5&operation=subtract"
curl "https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/calculate?a=10&b=5&operation=divide"
```
```json
{"result": 15.0}
```

---

## Task 5 — Random Number
**GET** `/random?min=50&max=200`
```bash
curl "https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/random?min=50&max=200"
```
```json
{"min": 50, "max": 200, "randomNumber": 142}
```

---

## Task 6 — Send Message (POST)
**POST** `/message`
```bash
curl -X POST https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/message \
  -H "Content-Type: application/json" \
  -d '{"name": "Ani", "message": "Hello Lambda"}'
```
```json
{"received": true, "name": "Ani", "message": "Hello Lambda"}
```

---

## Task 7 — Student Registration
**POST** `/students`
```bash
curl -X POST https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/students \
  -H "Content-Type: application/json" \
  -d '{"name": "Aram", "age": 16, "course": "IoT"}'
```
```json
{"success": true, "message": "Student Aram registered for IoT"}
```

---

## Task 8 — Temperature Converter
**GET** `/convert?value=25&from=celsius&to=fahrenheit`
```bash
curl "https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/convert?value=25&from=celsius&to=fahrenheit"
```
```json
{"value": 25.0, "from": "celsius", "to": "fahrenheit", "result": 77.0}
```

---

## Task 9 — Save File to S3
**POST** `/save`
```bash
curl -X POST https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/save \
  -H "Content-Type: application/json" \
  -d '{"filename": "message1.json", "name": "Ani", "message": "Hello from API"}'
```
```json
{"success": true, "message": "Data saved to S3", "path": "messages/message1.json"}
```

---

## Task 10 — Read File from S3
**GET** `/files/{filename}`
```bash
curl https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/files/message1.json
```
```json
{"filename": "message1.json", "content": {"name": "Ani", "message": "Hello from API"}}
```

---

## Task 11 — Delete File from S3
**DELETE** `/files/{filename}`
```bash
curl -X DELETE https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/files/message1.json
```
```json
{"success": true, "message": "File deleted", "filename": "message1.json"}
```

---

## Task 12 — Notes API (POST / GET / DELETE)
**POST** `/notes`
```bash
curl -X POST https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/notes \
  -H "Content-Type: application/json" \
  -d '{"noteId": "note1", "content": "My first serverless note"}'
```
**GET** `/notes/{noteId}`
```bash
curl https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/notes/note1
```
**DELETE** `/notes/{noteId}`
```bash
curl -X DELETE https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/notes/note1
```

---

## Task 13 — Student Records API (POST / GET / DELETE)
**POST** `/students-records`
```bash
curl -X POST https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/students-records \
  -H "Content-Type: application/json" \
  -d '{"studentId": "student1", "name": "Aram", "age": 16, "course": "IoT"}'
```
**GET** `/students-records/{studentId}`
```bash
curl https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/students-records/student1
```
**DELETE** `/students-records/{studentId}`
```bash
curl -X DELETE https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/students-records/student1
```

---

## Task 14 — Weather Data Collector (IoT Sensor Logger)
S3 path: `weather/{device_id}/{date}.json` | Device ID range: `1–48`

**POST** `/collect` — Fetch weather data and save to S3
```bash
curl -X POST https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/collect \
  -H "Content-Type: application/json" \
  -d '{"device_id": "23", "start_time": "2026-05-13", "end_time": "2026-05-13"}'
```
```json
{"success": true, "message": "Weather data saved to S3", "path": "weather/23/2026-05-13.json", "records_saved": 85}
```

**GET** `/collect?device_id=23&date=2026-05-13` — Read saved weather data from S3
```bash
curl "https://2zmoo70wj4.execute-api.us-east-1.amazonaws.com/dev/collect?device_id=23&date=2026-05-13"
```
```json
{"device_id": "23", "date": "2026-05-13", "records_count": 85, "data": [...]}
```