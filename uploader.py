import os
import sys
import json
import httplib2
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

# Scopes needed to upload videos to YouTube
SCOPES = ['https://www.googleapis.com/auth/youtube.upload']
CLIENT_SECRETS_FILE = os.path.join(os.path.dirname(__file__), 'client_secret.json')
TOKEN_FILE = os.path.join(os.path.dirname(__file__), 'token.json')

def get_authenticated_service():
    """Handles OAuth 2.0 flow and returns an authorized YouTube service instance."""
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CLIENT_SECRETS_FILE):
                print(f"❌ Error: '{CLIENT_SECRETS_FILE}' nahi mila!")
                print("Aapko Google Cloud Console se 'client_secret.json' download karke is folder mein rakhna hoga.")
                return None
            flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRETS_FILE, SCOPES)
            creds = flow.run_local_server(port=8080)
        
        with open(TOKEN_FILE, 'w') as token:
            token.write(creds.to_json())

    return build('youtube', 'v3', credentials=creds)

def upload_short(file_path, title, description, tags, privacy_status="public", category_id="27"):
    """
    Uploads a short video to YouTube.
    privacy_status can be: 'public', 'private', or 'unlisted'.
    category_id '27' = Education (high CPM)
    """
    youtube = get_authenticated_service()
    if not youtube:
        return None

    # Adding #Shorts in title and description is critical for YouTube algorithm
    if "#Shorts" not in title:
        title = f"{title} #Shorts"
    if "#Shorts" not in description:
        description = f"{description}\n\n#Shorts #PsychologyFacts #Facts #ViralShorts"

    body = {
        'snippet': {
            'title': title,
            'description': description,
            'tags': tags,
            'categoryId': category_id
        },
        'status': {
            'privacyStatus': privacy_status,
            'selfDeclaredMadeForKids': False
        }
    }

    media = MediaFileUpload(file_path, chunksize=-1, resumable=True, mimetype="video/mp4")

    print(f"🚀 Uploading '{title}' to YouTube ({privacy_status})...")
    request = youtube.videos().insert(
        part=','.join(body.keys()),
        body=body,
        media_body=media
    )

    response = request.execute()
    video_id = response.get('id')
    print(f" Video uploaded successfully! Video URL: https://youtu.be/{video_id}")
    return video_id

if __name__ == "__main__":
    test_video = os.path.join(os.path.dirname(__file__), "output", "viral_psychology_short.mp4")
    if os.path.exists(test_video):
        print("Ready to upload. Run upload_short(...) with your credentials.")
    else:
        print(f"Video file {test_video} not found. Generate it first!")
