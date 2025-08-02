from apscheduler.schedulers.background import BackgroundScheduler
from instagram import get_recent_comments, delete_comment
from detector import is_abusive
from database import get_all_users
import logging

def monitor_instagram():
    for user_id, token in get_all_users():
        comments = get_recent_comments(user_id, token)
        for comment in comments:
            if is_abusive(comment['text']):
                deleted = delete_comment(comment['id'], token)
                status = "DELETED" if deleted else "FLAGGED"
                logging.warning(f"{status} | {comment['username']}: {comment['text']}")

def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(monitor_instagram, 'interval', minutes=2)
    scheduler.start()


### instagram.py
import requests

def get_recent_comments(instagram_user_id, access_token):
    url = f"https://graph.facebook.com/v18.0/{instagram_user_id}/media?fields=id,caption,comments{{id,text,username}}&access_token={access_token}"
    res = requests.get(url)
    data = res.json()
    comments = []
    for post in data.get("data", []):
        post_comments = post.get("comments", {}).get("data", [])
        for comment in post_comments:
            comments.append({"post_id": post['id'], **comment})
    return comments

def delete_comment(comment_id, access_token):
    url = f"https://graph.facebook.com/v18.0/{comment_id}?access_token={access_token}"
    res = requests.delete(url)
    return res.status_code == 200