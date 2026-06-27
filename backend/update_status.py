import sys
sys.path.append('backend')
from flask import Flask
from backend.database import get_db
import os
from dotenv import load_dotenv
from backend.models.user import UserModel
from datetime import datetime
from backend.utils.helpers import now_ist

load_dotenv('backend/.env')
app = Flask(__name__)
with app.app_context():
    db = get_db()
    policies = list(db['policies'].find({}, {'policy_no': 1, 'status': 1, 'end_date': 1}))
    now = now_ist()
    
    for p in policies:
        end_date = p.get('end_date')
        status = p.get('status')
        # If no status is set, default to active
        if not status:
            db['policies'].update_one({'_id': p['_id']}, {'$set': {'status': 'active'}})
            status = 'active'
            
        import pytz
        if end_date and isinstance(end_date, datetime):
            if end_date.tzinfo is None:
                end_date = pytz.timezone('Asia/Kolkata').localize(end_date)
            if end_date < now and status == 'active':
                db['policies'].update_one({'_id': p['_id']}, {'$set': {'status': 'expired'}})
                print(f"Expired policy {p.get('policy_no')}")
            
    print("Done checking and updating statuses.")
