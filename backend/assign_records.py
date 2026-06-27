import sys
sys.path.append('backend')
from flask import Flask
from backend.database import get_db
import os
from dotenv import load_dotenv
from backend.models.user import UserModel

load_dotenv('backend/.env')
app = Flask(__name__)
with app.app_context():
    agent = UserModel.find_by_email('agent@test.com')
    if agent:
        agent_id = str(agent['id'])
        agent_name = agent['name']
        print(f'Found agent: {agent_name} ({agent_id})')
        
        db = get_db()
        
        # Update policies
        pol_res = db['policies'].update_many(
            {'$or': [{'agent_id': None}, {'agent_id': ''}, {'agent_id': {'$exists': False}}]}, 
            {'$set': {'agent_id': agent_id, 'agent_name': agent_name}}
        )
        print(f'Updated {pol_res.modified_count} policies')
        
        # Update claims
        clm_res = db['claims'].update_many(
            {'$or': [{'agent_id': None}, {'agent_id': ''}, {'agent_id': {'$exists': False}}]}, 
            {'$set': {'agent_id': agent_id}}
        )
        print(f'Updated {clm_res.modified_count} claims')
        
        # Update customers
        cus_res = db['customers'].update_many(
            {'$or': [{'agent_id': None}, {'agent_id': ''}, {'agent_id': {'$exists': False}}]}, 
            {'$set': {'agent_id': agent_id, 'agent_name': agent_name}}
        )
        print(f'Updated {cus_res.modified_count} customers')
