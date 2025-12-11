import requests
import os
from dotenv import load_dotenv
import json
import time

# Load environmental variables into the program
load_dotenv()

TOKEN = os.environ.get('GITHUB_TOKEN')
headers = {"Authorization": f"Bearer {TOKEN}", "Accepts": "application/json", "User-Agent": "MyApp/1.0"}

filename = 'github.json'

session = requests.Session()

def main():
    # gitHub_contribution('tomi3-11')
    # users = get_users('Kenya')
    # print(users)
    # for user in users[:10]:
    #     print(user)
    all_users()
    all_user_contribution()
    
    
        


def gitHub_contribution(username):

    url = "https://api.github.com/graphql"

    query = """
    query($username: String!) {
    user(login: $username) { 
        login
        name
        contributionsCollection(from:"2025-01-01T00:00:00Z", to:"2025-12-31T23:59:59Z") {
        totalCommitContributions
        totalPullRequestContributions
        totalIssueContributions
        contributionCalendar {
            totalContributions
        }
        }
        followers { totalCount }
        repositories(privacy: PUBLIC) { totalCount }
    }
    }
    """
    
    variables = {"username": username}
    try:

        response = requests.post(url, json={'query': query, 'variables': variables}, headers=headers)
        data = response.json()
    except requests.exceptions.ConnectionError as e:
        print("Connection error:", e)
    
    write_to_file(data)

    # print(data)
    
def write_to_file(data):
    with open(filename, 'a') as file_obj:
        json.dump(data, file_obj, indent=4)
    print("Saved to json successfully!!")
    
    
def get_users(country):
    users = []
    pages = 1
    max_results = 1000
    per_page = 100
    
    while True:
        url = f"https://api.github.com/search/users?q=location:'{country}'&per_page={per_page}&page={pages}"
        response = requests.get(url, headers=headers)
        
        data = response.json()
        
        all_items = data['items']
        if all_items == []:
            print("finished")
            break
        
        with open('debug.json', 'a') as file:
            json.dump(all_items, file, indent=4)
        print("Debug created successfully!")
        
        users.extend(all_items)
        
        if len(users) >= max_results:
            users = users[:max_results]
            break
        
        if len(all_items) < per_page:
            break
        
        pages += 1
        time.sleep(1)
        
    return users

def all_users():
    # details = get_users('juba')
    # country = ['juba', 'yei', 'wau']
    details = get_users('juba')
    
    length = len(details)
    
    print(f"Total users: {length}")
    for i in range(length):
        user = details[i]['login']
        with open('users.txt', 'a') as file:
            # json.dump(user, file, indent=4)
            file.write(f"{user}\n")
    print("Debug created successfully!")


def all_user_contribution():
    # Load contents from the file
    with open('users.txt', 'r') as file:
        # data = file.readlines()
        data = [line.strip() for line in file if line.strip()]
    # print(data)
        
    for i, user in enumerate(data, start=1):
        print(f"Processing user {i}/{len(data)}: {user.strip()}")
        gitHub_contribution(user)
        time.sleep(1.5)
        # print(user)
    print("All users Logged!")


if __name__ == "__main__":
    main()