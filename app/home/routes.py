# -*- encoding: utf-8 -*-
"""
License: MIT
Copyright (c) 2019 - present AppSeed.us
"""

from app.home import blueprint
from flask import render_template, redirect, url_for, request, jsonify, flash
from flask_login import login_required, current_user
from app import login_manager
from jinja2 import TemplateNotFound
from app.admin.mongodb import MongoDB, convert_objectid_to_str
from bson import ObjectId
from datetime import datetime

@blueprint.route('/index')
@login_required
def index():
    
    #if not current_user.is_authenticated:
    #    return redirect(url_for('base_blueprint.login'))
    
    # Fetch jobs from MongoDB
    try:
        collection = MongoDB.get_collection()
        # Get all jobs, sorted by _id descending (newest first)
        jobs = list(collection.find().sort('_id', -1))
        jobs = [convert_objectid_to_str(job) for job in jobs]
    except Exception as e:
        # If there's an error, show empty list
        jobs = []
    
    return render_template('index.html', jobs=jobs)

@blueprint.route('/job/<job_id>')
@login_required
def job_detail(job_id):
    """Display job details page"""
    try:
        collection = MongoDB.get_collection()
        job = collection.find_one({'_id': ObjectId(job_id)})
        if not job:
            return render_template('page-404.html'), 404
        
        job = convert_objectid_to_str(job)
        return render_template('job_detail.html', job=job)
    except Exception as e:
        return render_template('page-500.html'), 500

@blueprint.route('/apply/<job_id>', methods=['POST'])
@login_required
def apply_job(job_id):
    """Handle job application submission"""
    try:
        collection = MongoDB.get_collection()
        job = collection.find_one({'_id': ObjectId(job_id)})
        if not job:
            return jsonify({'success': False, 'error': 'Job not found'}), 404
        
        # Here you can add logic to save the application to a database
        # For now, we'll just return success
        # You might want to create an 'applications' collection and save:
        # - user_id: current_user.id
        # - job_id: job_id
        # - applied_date: datetime.now()
        # - status: 'Applied'
        
        return jsonify({'success': True, 'message': 'Application successfully submitted'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@blueprint.route('/<template>')
def route_template(template):

    if not current_user.is_authenticated:
        return redirect(url_for('base_blueprint.login'))

    try:

        return render_template(template + '.html')

    except TemplateNotFound:
        return render_template('page-404.html'), 404
    
    except:
        return render_template('page-500.html'), 500
