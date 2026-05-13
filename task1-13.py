import json
import random
import boto3

S3_BUCKET = 'tumolabs-lambda'
s3 = boto3.client('s3')


def handle_get_dev(event):
    return {"message": "GET /dev"}

def handle_hello(event):
    params = event.get('queryStringParameters') or {}
    name = params.get('name')
    if not name:
        return {"message": "Hello from Lambda", "method": event['httpMethod']}
    return {"message": f"Hello {name}"}

def handle_users(event):
    params = event.get('pathParameters') or {}
    username   = params.get('username')
    return {"message": f"Hello {username}"}

def handle_calculate(event):
    params = event.get('queryStringParameters') or {}
    a = params.get('a')
    b = params.get('b')
    operation = params.get('operation')

    if a is None or b is None or operation is None:
        return {"message": "Missing parameters: 'a', 'b', and 'operation' are required"}
    try:
        a = float(a)
        b = float(b)
    except ValueError:
        return {"message": "Parameters 'a' and 'b' must be numbers"}

    if operation == 'add':
        result = a + b
    elif operation == 'subtract':
        result = a - b
    elif operation == 'multiply':
        result = a * b
    elif operation == 'divide':
        if b == 0:
            return {"message": "Cannot divide by zero"}
        result = a / b
    else:
        return {"message": "Invalid operation. Use: add, subtract, multiply, divide"}

    return {"result": result}


def handle_random(event):
    params = event.get('queryStringParameters') or {}
    min_val = int(params.get('min', 1))
    max_val = int(params.get('max', 100))
    return {
        "min": min_val,
        "max": max_val,
        "randomNumber": random.randint(min_val, max_val)
    }


def handle_message(event):
    try:
        body = json.loads(event.get('body') or '{}')
    except json.JSONDecodeError:
        return {"received": False, "error": "Invalid JSON body"}

    name = body.get('name')
    message = body.get('message')

    if not name or not message:
        return {"received": False, "error": "Missing 'name' or 'message' in request body"}

    return {
        "received": True,
        "name": name,
        "message": message
    }


def handle_students(event):
    try:
        body = json.loads(event.get('body') or '{}')
    except json.JSONDecodeError:
        return {"success": False, "error": "Invalid JSON body"}

    name = body.get('name')
    age = body.get('age')
    course = body.get('course')

    if not name or age is None or not course:
        return {"success": False, "error": "Missing required fields: 'name', 'age', 'course'"}

    if not isinstance(age, int) or age <= 0:
        return {"success": False, "error": "'age' must be a positive integer"}

    return {
        "success": True,
        "message": f"Student {name} registered for {course}"
    }


def handle_convert(event):
    params = event.get('queryStringParameters') or {}
    value = params.get('value')
    from_unit = params.get('from', '').lower()
    to_unit = params.get('to', '').lower()

    if value is None or not from_unit or not to_unit:
        return {"error": "Missing required parameters: 'value', 'from', 'to'"}

    try:
        value = float(value)
    except ValueError:
        return {"error": "'value' must be a number"}

    supported = ['celsius', 'fahrenheit', 'kelvin']
    if from_unit not in supported or to_unit not in supported:
        return {"error": f"Unsupported unit. Use: {', '.join(supported)}"}

    if from_unit == to_unit:
        result = value
    elif from_unit == 'celsius' and to_unit == 'fahrenheit':
        result = value * 9 / 5 + 32
    elif from_unit == 'celsius' and to_unit == 'kelvin':
        result = value + 273.15
    elif from_unit == 'fahrenheit' and to_unit == 'celsius':
        result = (value - 32) * 5 / 9
    elif from_unit == 'fahrenheit' and to_unit == 'kelvin':
        result = (value - 32) * 5 / 9 + 273.15
    elif from_unit == 'kelvin' and to_unit == 'celsius':
        result = value - 273.15
    elif from_unit == 'kelvin' and to_unit == 'fahrenheit':
        result = (value - 273.15) * 9 / 5 + 32

    return {
        "value": value,
        "from": from_unit,
        "to": to_unit,
        "result": round(result, 2)
    }


def handle_save(event):
    try:
        body = json.loads(event.get('body') or '{}')
    except json.JSONDecodeError:
        return {"success": False, "error": "Invalid JSON body"}

    filename = body.get('filename')
    if not filename:
        return {"success": False, "error": "Missing required field: 'filename'"}

    path = f"messages/{filename}"

    try:
        s3.put_object(
            Bucket=S3_BUCKET,
            Key=path,
            Body=json.dumps(body),
            ContentType='application/json'
        )
    except Exception as e:
        return {"success": False, "error": str(e)}

    return {
        "success": True,
        "message": "Data saved to S3",
        "path": path
    }


def handle_read_file(event):
    params = event.get('pathParameters') or {}
    filename = params.get('filename')

    if not filename:
        return {"success": False, "error": "Missing filename in path"}

    path = f"messages/{filename}"

    try:
        response = s3.get_object(Bucket=S3_BUCKET, Key=path)
        content = json.loads(response['Body'].read().decode('utf-8'))
    except s3.exceptions.NoSuchKey:
        return {"success": False, "error": f"File '{filename}' not found in S3"}
    except Exception as e:
        return {"success": False, "error": str(e)}

    return {
        "filename": filename,
        "content": content
    }


def handle_delete_file(event):
    params = event.get('pathParameters') or {}
    filename = params.get('filename')

    if not filename:
        return {"success": False, "error": "Missing filename in path"}

    path = f"messages/{filename}"

    try:
        s3.head_object(Bucket=S3_BUCKET, Key=path)
    except Exception:
        return {"success": False, "error": f"File '{filename}' not found in S3"}

    try:
        s3.delete_object(Bucket=S3_BUCKET, Key=path)
    except Exception as e:
        return {"success": False, "error": str(e)}

    return {
        "success": True,
        "message": "File deleted",
        "filename": filename
    }


def handle_save_note(event):
    try:
        body = json.loads(event.get('body') or '{}')
    except json.JSONDecodeError:
        return {"success": False, "error": "Invalid JSON body"}

    note_id = body.get('noteId')
    content = body.get('content')

    if not note_id or not content:
        return {"success": False, "error": "Missing required fields: 'noteId', 'content'"}

    path = f"notes/{note_id}.json"

    try:
        s3.put_object(
            Bucket=S3_BUCKET,
            Key=path,
            Body=json.dumps({"noteId": note_id, "content": content}),
            ContentType='application/json'
        )
    except Exception as e:
        return {"success": False, "error": str(e)}

    return {
        "success": True,
        "message": "Note saved",
        "path": path
    }


def handle_get_note(event):
    params = event.get('pathParameters') or {}
    note_id = params.get('noteId')

    if not note_id:
        return {"success": False, "error": "Missing noteId in path"}

    path = f"notes/{note_id}.json"

    try:
        response = s3.get_object(Bucket=S3_BUCKET, Key=path)
        content = json.loads(response['Body'].read().decode('utf-8'))
    except Exception:
        return {"success": False, "error": f"Note '{note_id}' not found"}

    return content


def handle_delete_note(event):
    params = event.get('pathParameters') or {}
    note_id = params.get('noteId')

    if not note_id:
        return {"success": False, "error": "Missing noteId in path"}

    path = f"notes/{note_id}.json"

    try:
        s3.head_object(Bucket=S3_BUCKET, Key=path)
    except Exception:
        return {"success": False, "error": f"Note '{note_id}' not found"}

    try:
        s3.delete_object(Bucket=S3_BUCKET, Key=path)
    except Exception as e:
        return {"success": False, "error": str(e)}

    return {
        "success": True,
        "message": "Note deleted"
    }


def handle_save_student(event):
    try:
        body = json.loads(event.get('body') or '{}')
    except json.JSONDecodeError:
        return {"success": False, "error": "Invalid JSON body"}

    student_id = body.get('studentId')
    name = body.get('name')
    age = body.get('age')
    course = body.get('course')

    if not student_id or not name or age is None or not course:
        return {"success": False, "error": "Missing required fields: 'studentId', 'name', 'age', 'course'"}

    if not isinstance(age, int) or age <= 0:
        return {"success": False, "error": "'age' must be a positive integer"}

    path = f"students/{student_id}.json"

    try:
        s3.put_object(
            Bucket=S3_BUCKET,
            Key=path,
            Body=json.dumps({"studentId": student_id, "name": name, "age": age, "course": course}),
            ContentType='application/json'
        )
    except Exception as e:
        return {"success": False, "error": str(e)}

    return {
        "success": True,
        "message": "Student saved",
        "path": path
    }


def handle_get_student(event):
    params = event.get('pathParameters') or {}
    student_id = params.get('studentId')

    if not student_id:
        return {"success": False, "error": "Missing studentId in path"}

    path = f"students/{student_id}.json"

    try:
        response = s3.get_object(Bucket=S3_BUCKET, Key=path)
        content = json.loads(response['Body'].read().decode('utf-8'))
    except Exception:
        return {"success": False, "error": f"Student '{student_id}' not found"}

    return content


def handle_delete_student(event):
    params = event.get('pathParameters') or {}
    student_id = params.get('studentId')

    if not student_id:
        return {"success": False, "error": "Missing studentId in path"}

    path = f"students/{student_id}.json"

    try:
        s3.head_object(Bucket=S3_BUCKET, Key=path)
    except Exception:
        return {"success": False, "error": f"Student '{student_id}' not found"}

    try:
        s3.delete_object(Bucket=S3_BUCKET, Key=path)
    except Exception as e:
        return {"success": False, "error": str(e)}

    return {
        "success": True,
        "message": "Student deleted",
        "studentId": student_id
    }


def handle_update_item(event):
    return {"message": "PUT /dev/items"}

def handle_delete_item(event):
    return {"message": "DELETE /dev/items"}


routes = {
    ("GET",    "/"):                 handle_get_dev,
    ("GET",    "/hello"):            handle_hello,
    ("GET",    "/users/{username}"): handle_users,
    ("GET",    "/calculate"):        handle_calculate,
    ("GET",    "/random"):           handle_random,
    ("GET",    "/convert"):          handle_convert,
    ("POST",   "/message"):          handle_message,
    ("POST",   "/students"):         handle_students,
    ("POST",   "/save"):              handle_save,
    ("GET",    "/files/{filename}"): handle_read_file,
    ("DELETE", "/files/{filename}"): handle_delete_file,
    ("POST",   "/notes"):             handle_save_note,
    ("GET",    "/notes/{noteId}"):    handle_get_note,
    ("DELETE", "/notes/{noteId}"):      handle_delete_note,
    ("POST",   "/students-records"):    handle_save_student,
    ("GET",    "/students-records/{studentId}"): handle_get_student,
    ("DELETE", "/students-records/{studentId}"): handle_delete_student,
    ("PUT",    "/items"):            handle_update_item,
    ("DELETE", "/items"):            handle_delete_item,
}


def lambda_handler(event, context):
    print("EVENT:", json.dumps(event))

    method = event.get('httpMethod') or event.get('requestContext', {}).get('http', {}).get('method')
    path = event.get('resource') or event.get('path') or event.get('rawPath', '/')

    handler = routes.get((method, path))
    if not handler:
        return {
            'statusCode': 404,
            'body': json.dumps({"message": "Not Found"})
        }

    return {
        'statusCode': 200,
        'body': json.dumps(handler(event))
    }
