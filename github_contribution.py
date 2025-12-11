import requests
import os
from dotenv import load_dotenv
import json

# Load environmental variables into the program
load_dotenv()

TOKEN = os.environ.get('GITHUB_TOKEN')

filename = 'github.json'

def main():
    gitHub_contribution()


def gitHub_contribution():

    url = "https://api.github.com/graphql"
    headers = {"Authorization": f"Bearer {TOKEN}"}

    query = """
    query {
    viewer {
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

    response = requests.post(url, json={'query': query}, headers=headers)
    data = response.json()
    
    write_to_file(data)

    print(data)
    
def write_to_file(data):
    with open(filename, 'w') as file_obj:
        json.dump(data, file_obj, indent=4)
    print("Saved to json successfully!!")


if __name__ == "__main__":
    main()