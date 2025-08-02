import requests

BASE_URL = "https://graph.facebook.com/v18.0"

def get_recent_comments(instagram_user_id, access_token):
    url = f"{BASE_URL}/{instagram_user_id}/media?fields=id,caption,comments{{id,text,username}}&access_token={access_token}"
    res = requests.get(url)
    data = res.json()
    comments = []
    for post in data.get("data", []):
        post_comments = post.get("comments", {}).get("data", [])
        for comment in post_comments:
            comments.append({"post_id": post['id'], **comment})
    return comments

def delete_comment(comment_id, access_token):
    url = f"{BASE_URL}/{comment_id}?access_token={access_token}"
    res = requests.delete(url)
    return res.status_code == 200
