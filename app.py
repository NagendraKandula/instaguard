from flask import Flask, redirect, request, jsonify
from scheduler import start_scheduler
import requests, os
from database import save_user_token

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET', 'supersecret')

FB_APP_ID = os.getenv('FB_APP_ID')
FB_APP_SECRET = os.getenv('FB_APP_SECRET')
REDIRECT_URI = os.getenv('REDIRECT_URI', 'http://localhost:5000/oauth/callback')

@app.route('/')
def index():
    return jsonify({"message": "InstaGuard is running"})

@app.route('/login')
def login():
    fb_oauth_url = (
        f"https://www.facebook.com/v18.0/dialog/oauth?"
        f"client_id={FB_APP_ID}&redirect_uri={REDIRECT_URI}"
        f"&scope=pages_show_list,instagram_basic,instagram_manage_comments"
    )
    return redirect(fb_oauth_url)

@app.route('/oauth/callback')
def callback():
    code = request.args.get('code')
    token_url = f"https://graph.facebook.com/v18.0/oauth/access_token"
    token_res = requests.get(token_url, params={
        'client_id': FB_APP_ID,
        'client_secret': FB_APP_SECRET,
        'redirect_uri': REDIRECT_URI,
        'code': code
    }).json()

    short_token = token_res.get('access_token')

    exchange_url = "https://graph.facebook.com/v18.0/oauth/access_token"
    long_token_res = requests.get(exchange_url, params={
        'grant_type': 'fb_exchange_token',
        'client_id': FB_APP_ID,
        'client_secret': FB_APP_SECRET,
        'fb_exchange_token': short_token
    }).json()

    long_token = long_token_res.get('access_token')

    pages = requests.get(f"https://graph.facebook.com/v18.0/me/accounts", params={
        'access_token': long_token
    }).json()
    page_id = pages['data'][0]['id']

    ig_account_res = requests.get(
        f"https://graph.facebook.com/v18.0/{page_id}",
        params={
            'fields': 'instagram_business_account',
            'access_token': long_token
        }
    ).json()

    instagram_user_id = ig_account_res['instagram_business_account']['id']
    save_user_token(instagram_user_id, long_token)
    return jsonify({"message": "Instagram connected", "ig_user_id": instagram_user_id})

if __name__ == '__main__':
    start_scheduler()
    app.run(debug=True)