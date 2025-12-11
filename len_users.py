import json

with open("users.txt", 'r') as f:
    data = f.readlines()

print("Total users:", len(data))


with open("debug.json", 'r') as file:
    data = json.load(file)
    
print(f"Total users: {len(data)}")