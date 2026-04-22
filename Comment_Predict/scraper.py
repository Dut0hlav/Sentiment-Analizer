import pandas as pd
from googleapiclient.discovery import build
import time
import re

API_KEY = 'AIzaSyCdD1WUpb3w0rsdpSD6uPoVxvOuegq06v8'
VIDEO_IDS = [
    "e0h0NaMrPis",
    "YbJOTdZBX1g",
    "46TrijGOdi4",
    "5YtVV1VJ4f8"
    
]

youtube = build('youtube', 'v3', developerKey=API_KEY)

positive_emojis = ['👍', '❤️', '😍', '🔥', '😄', '😁', '😊','😂','😭','🔥','👏',]
negative_emojis = ['👎', '😡', '🤮', '😠', '😤','💔',]

def has_positive_emoji(text):
    return int(any(e in text for e in positive_emojis))

def has_negative_emoji(text):
    return int(any(e in text for e in negative_emojis))

def has_thank_you(text):
    return int(bool(re.search(r'thanks|thank you|awesome|great|nice|excellent|well done|perfect|love|amazing|fantastic|brilliant|superb|cool|beautiful|incredible|wonderful|outstanding|enjoyed|good|10/10|lovely', text, re.IGNORECASE)))

def has_swearing(text):
    return int(bool(re.search(r'bad|sucks|boring|annoying|awful|terrible|poor|hate|dislike|lame|worst|useless|ridiculous|dull|cringe|pointless|broken', text, re.IGNORECASE)))

def get_upper_ratio(text):
    upper = sum(1 for c in text if c.isupper())
    return round(upper / len(text), 2) if text else 0

def get_comments(video_id, max_comments=500):
    comments = []
    request = youtube.commentThreads().list(
        part='snippet',
        videoId=video_id,
        maxResults=100,
        textFormat='plainText'
    )
    response = request.execute()

    while response and len(comments) < max_comments:
        for item in response['items']:
            comment = item['snippet']['topLevelComment']['snippet']['textDisplay']
            comments.append(comment)

        if 'nextPageToken' in response:
            request = youtube.commentThreads().list(
                part='snippet',
                videoId=video_id,
                pageToken=response['nextPageToken'],
                maxResults=100,
                textFormat='plainText'
            )
            response = request.execute()
        else:
            break

        time.sleep(1)

    return comments

all_data = []
for video_id in VIDEO_IDS:
    print(f"▶️ Načítám komentáře z videa: {video_id}")
    comments = get_comments(video_id)

    for text in comments:
        row = {
            "video_id": video_id,
            "comment": text,
            "length": len(text.split()),
            "has_thank_you": has_thank_you(text),
            "has_swearing": has_swearing(text),
            "positive_emoji": has_positive_emoji(text),
            "negative_emoji": has_negative_emoji(text),
            "upper_ratio": get_upper_ratio(text)
        }
        all_data.append(row)

df = pd.DataFrame(all_data)
df.to_csv("youtube_sentiment_comments.csv", index=False, encoding="utf-8")
print(f"✅ Hotovo! Uloženo {len(df)} komentářů do 'youtube_sentiment_comments.csv'")


