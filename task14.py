import json
import boto3
import urllib.request
from datetime import datetime

S3_BUCKET = 'tumolabs-lambda'
WEATHER_API = 'https://emvnh9buoh.execute-api.us-east-1.amazonaws.com/getData'

s3 = boto3.client('s3')


def fetch_weather(device_id, start_time, end_time):
    url = f"{WEATHER_API}?device_id={device_id}&start_time={start_time}&end_time={end_time}"
    with urllib.request.urlopen(url) as response:
        return json.loads(response.read().decode('utf-8'))


def parse_records(raw):
    keys = raw['keys']
    return [dict(zip(keys, row)) for row in raw['data']]


def save_to_s3(records, device_id, date):
    path = f"weather/{device_id}/{date}.json"
    s3.put_object(
        Bucket=S3_BUCKET,
        Key=path,
        Body=json.dumps(records, indent=2),
        ContentType='application/json'
    )
    return path


def validate_date(date_str):
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
        return True
    except ValueError:
        return False


def handle_collect(event):
    try:
        params = json.loads(event.get('body') or '{}')
    except json.JSONDecodeError:
        return 400, {"success": False, "error": "Invalid JSON body"}

    device_id  = params.get('device_id')
    start_time = params.get('start_time')
    end_time   = params.get('end_time')

    if not device_id or not start_time or not end_time:
        return 400, {"success": False, "error": "Missing required fields: 'device_id', 'start_time', 'end_time'"}

    try:
        device_id_int = int(device_id)
        if not (1 <= device_id_int <= 48):
            raise ValueError
    except ValueError:
        return 400, {"success": False, "error": "device_id must be an integer between 1 and 48"}

    if not validate_date(start_time) or not validate_date(end_time):
        return 400, {"success": False, "error": "Invalid date format. Use YYYY-MM-DD (e.g. 2026-05-13)"}

    if start_time > end_time:
        return 400, {"success": False, "error": "start_time must be before or equal to end_time"}

    try:
        raw = fetch_weather(device_id, start_time, end_time)
    except Exception as e:
        return 502, {"success": False, "error": f"Failed to fetch weather data: {str(e)}"}

    records = parse_records(raw)

    try:
        path = save_to_s3(records, device_id, start_time)
    except Exception as e:
        return 500, {"success": False, "error": f"Failed to save to S3: {str(e)}"}

    return 200, {
        "success": True,
        "message": "Weather data saved to S3",
        "path": path,
        "device_id": device_id,
        "start_time": start_time,
        "end_time": end_time,
        "records_saved": len(records)
    }


def handle_get_weather(event):
    params = event.get('queryStringParameters') or {}
    device_id = params.get('device_id')
    date      = params.get('date')

    if not device_id or not date:
        return 400, {"success": False, "error": "Missing required parameters: 'device_id', 'date'"}

    try:
        device_id_int = int(device_id)
        if not (1 <= device_id_int <= 48):
            raise ValueError
    except ValueError:
        return 400, {"success": False, "error": "device_id must be an integer between 1 and 48"}

    if not validate_date(date):
        return 400, {"success": False, "error": "Invalid date format. Use YYYY-MM-DD (e.g. 2026-05-13)"}

    path = f"weather/{device_id}/{date}.json"

    try:
        response = s3.get_object(Bucket=S3_BUCKET, Key=path)
        records = json.loads(response['Body'].read().decode('utf-8'))
    except Exception:
        return 404, {"success": False, "error": f"No data found for device {device_id} on {date}"}

    return 200, {
        "device_id": device_id,
        "date": date,
        "records_count": len(records),
        "data": records
    }


def lambda_handler(event, context):
    method = event.get('httpMethod') or event.get('requestContext', {}).get('http', {}).get('method')

    if method == 'POST':
        status, body = handle_collect(event)
    elif method == 'GET':
        status, body = handle_get_weather(event)
    else:
        status, body = 405, {"success": False, "error": "Method not allowed"}

    return {
        'statusCode': status,
        'body': json.dumps(body)
    }

    # Validate required params
    if not device_id or not start_time or not end_time:
        return {
            'statusCode': 400,
            'body': json.dumps({"success": False, "error": "Missing required parameters: 'device_id', 'start_time', 'end_time'"})
        }

    # Validate device_id range 1-48
    try:
        device_id_int = int(device_id)
        if not (1 <= device_id_int <= 48):
            raise ValueError
    except ValueError:
        return {
            'statusCode': 400,
            'body': json.dumps({"success": False, "error": "device_id must be an integer between 1 and 48"})
        }

    # Validate date format YYYY-MM-DD
    if not validate_date(start_time) or not validate_date(end_time):
        return {
            'statusCode': 400,
            'body': json.dumps({"success": False, "error": "Invalid date format. Use YYYY-MM-DD (e.g. 2026-05-13)"})
        }

    if start_time > end_time:
        return {
            'statusCode': 400,
            'body': json.dumps({"success": False, "error": "start_time must be before or equal to end_time"})
        }

    try:
        raw = fetch_weather(device_id, start_time, end_time)
    except Exception as e:
        return {
            'statusCode': 502,
            'body': json.dumps({"success": False, "error": f"Failed to fetch weather data: {str(e)}"})
        }

    records = parse_records(raw)

    try:
        path = save_to_s3(records, device_id, start_time)
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({"success": False, "error": f"Failed to save to S3: {str(e)}"})
        }

    return {
        'statusCode': 200,
        'body': json.dumps({
            "success": True,
            "message": "Weather data saved to S3",
            "path": path,
            "device_id": device_id,
            "start_time": start_time,
            "end_time": end_time,
            "records_saved": len(records)
        })
    }
