# Example AI-generated code (with common issues)

def divide(a, b):
    return a / b

def process_data(data):
    result = []
    for i in range(len(data)):
        result.append(data[i] * 2)
    return result

def calculate_average(numbers):
    total = 0
    count = 0
    for n in numbers:
        total += n
        count += 1
    return total / count

def find_user(users, user_id):
    for user in users:
        if user['id'] == user_id:
            return user
    return None
