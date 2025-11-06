# -*- encoding: utf-8 -*-
"""
License: MIT
Copyright (c) 2019 - present AppSeed.us
"""

from flask import render_template, redirect, request, url_for, session, jsonify, flash, current_app
from flask_login import login_required, current_user
from bson import ObjectId
import json
from datetime import datetime
import os
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
from textwrap import wrap

from app.admin import blueprint
from app.base.forms import LoginForm
from app.base.models import User
from app.base.util import verify_pass
from app.admin.mongodb import MongoDB, convert_objectid_to_str

# Sample data for demonstration - in production, this would come from database
SAMPLE_APPLICATIONS = [
    {
        'id': 1,
        'candidate_name': 'Shivali',
        'candidate_email': 'shivalala2023@gmail.com',
        'candidate_phone': '8187276365',
        'position': 'Senior Software Engineer',
        'applied_date': 'Oct 15, 2025',
        'status': 'Applied'
    },
    {
        'id': 2,
        'candidate_name': 'Varun Sonawane',
        'candidate_email': 'theguy2301@gmail.com',
        'candidate_phone': '18129293270',
        'position': 'Financial Analyst',
        'applied_date': 'Oct 12, 2025',
        'status': 'Applied'
    },
    {
        'id': 3,
        'candidate_name': 'Neeha Agrawal',
        'candidate_email': 'neehagrawal2023@gmail.com',
        'candidate_phone': '785456560874',
        'position': 'Data Science Analyst',
        'applied_date': 'Oct 10, 2025',
        'status': 'Interview'    
    },
    {
        'id': 4,
        'candidate_name': 'Shamika Karnik',
        'candidate_email': 'shamika3456@gmail.com',
        'candidate_phone': '785456560874',
        'position': 'Associate Designer',
        'applied_date': 'Oct 05, 2025',
        'status': 'Reviewing'
    }
]

def require_admin():
    """Check if user is admin logged in"""
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_blueprint.admin_login'))
    return None

@blueprint.route('/login', methods=['GET', 'POST'])
def admin_login():
    login_form = LoginForm(request.form)
    if 'login' in request.form:
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        
        # For demo purposes, accept any user. In production, check for admin role
        if user and verify_pass(password, user.password):
            session['admin_logged_in'] = True
            session['admin_user'] = user.username
            return redirect(url_for('admin_blueprint.recruiter_dashboard'))
        
        return render_template('admin/login.html', msg='Wrong user or password', form=login_form)
    
    if session.get('admin_logged_in'):
        return redirect(url_for('admin_blueprint.recruiter_dashboard'))
    
    return render_template('admin/login.html', form=login_form)

@blueprint.route('/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    session.pop('admin_user', None)
    return redirect(url_for('admin_blueprint.admin_login'))

@blueprint.route('/dashboard')
def recruiter_dashboard():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_blueprint.admin_login'))
    
    # Calculate statistics
    total_applications = len(SAMPLE_APPLICATIONS)
    new_applications = len([a for a in SAMPLE_APPLICATIONS if a['status'] == 'Applied'])
    under_review = len([a for a in SAMPLE_APPLICATIONS if a['status'] == 'Reviewing'])
    interview_stage = len([a for a in SAMPLE_APPLICATIONS if a['status'] == 'Interview'])
    
    # Status breakdown for pie chart
    status_counts = {
        'Applied': len([a for a in SAMPLE_APPLICATIONS if a['status'] == 'Applied']),
        'Reviewing': len([a for a in SAMPLE_APPLICATIONS if a['status'] == 'Reviewing']),
        'Interview': len([a for a in SAMPLE_APPLICATIONS if a['status'] == 'Interview'])
    }
    
    return render_template('admin/dashboard.html',
                         total_applications=total_applications,
                         new_applications=new_applications,
                         under_review=under_review,
                         interview_stage=interview_stage,
                         applications=SAMPLE_APPLICATIONS,
                         status_counts=status_counts)

# Jobs Management Routes

@blueprint.route('/jobs')
def jobs_list():
    check = require_admin()
    if check:
        return check
    
    try:
        collection = MongoDB.get_collection()
        
        # Pagination parameters
        page = request.args.get('page', 1, type=int)
        per_page = 25
        
        # Calculate skip value
        skip = (page - 1) * per_page
        
        # Get total count for pagination
        total_jobs = collection.count_documents({})
        total_pages = (total_jobs + per_page - 1) // per_page  # Ceiling division
        
        # Fetch jobs with pagination, sorted by _id descending (newest first)
        jobs = list(collection.find().sort('_id', -1).skip(skip).limit(per_page))
        jobs = [convert_objectid_to_str(job) for job in jobs]
        
        return render_template('admin/jobs.html', 
                             jobs=jobs,
                             page=page,
                             per_page=per_page,
                             total_jobs=total_jobs,
                             total_pages=total_pages)
    except Exception as e:
        flash(f'Error loading jobs: {str(e)}', 'danger')
        return render_template('admin/jobs.html', 
                             jobs=[],
                             page=1,
                             per_page=25,
                             total_jobs=0,
                             total_pages=0)

@blueprint.route('/jobs/api/<job_id>')
def job_api(job_id):
    """API endpoint to get job data as JSON"""
    check = require_admin()
    if check:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        collection = MongoDB.get_collection()
        job = collection.find_one({'_id': ObjectId(job_id)})
        if not job:
            return jsonify({'error': 'Job not found'}), 404
        
        job = convert_objectid_to_str(job)
        return jsonify(job)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@blueprint.route('/jobs/create', methods=['GET', 'POST'])
def job_create():
    check = require_admin()
    if check:
        return check
    
    if request.method == 'POST':
        try:
            collection = MongoDB.get_collection()
            # Generate a unique job_id if not provided (using timestamp)
            import time
            job_id_value = request.form.get('job_id')
            if not job_id_value:
                job_id_value = int(time.time() * 1000)  # Use timestamp as default
            
            job_data = {
                'job_id': int(job_id_value),
                'company_name': request.form.get('company_name', 'Wells Fargo'),
                'title': request.form.get('title'),
                'description': request.form.get('description', ''),
                'location': request.form.get('location'),
                'formatted_work_type': request.form.get('formatted_work_type', 'Full-time'),
                'formatted_experience_level': request.form.get('formatted_experience_level', 'Associate'),
                'listed_date': request.form.get('listed_date', ''),
                'listed_time_only': request.form.get('listed_time_only', '')
            }
            
            # Handle annual_salary - convert to float or omit if empty
            annual_salary_value = request.form.get('annual_salary', '').strip()
            if annual_salary_value:
                try:
                    job_data['annual_salary'] = float(annual_salary_value)
                except ValueError:
                    pass  # Skip if invalid
            result = collection.insert_one(job_data)
            flash('Job created successfully!', 'success')
            return redirect(url_for('admin_blueprint.jobs_list'))
        except Exception as e:
            flash(f'Error creating job: {str(e)}', 'danger')
    
    # Set default date and time for new job
    current_date = datetime.now().strftime('%Y-%m-%d')
    current_time = datetime.now().strftime('%H:%M:%S')
    
    return render_template('admin/job_form.html', job=None, action='create', 
                         default_date=current_date, default_time=current_time)

@blueprint.route('/jobs/edit/<job_id>', methods=['GET', 'POST'])
def job_edit(job_id):
    check = require_admin()
    if check:
        return check
    
    try:
        collection = MongoDB.get_collection()
        
        if request.method == 'POST':
            job_id_value = request.form.get('job_id')
            # If editing and job_id not provided, preserve existing job_id
            existing_job = collection.find_one({'_id': ObjectId(job_id)})
            
            job_data = {
                'company_name': request.form.get('company_name', 'Wells Fargo'),
                'title': request.form.get('title'),
                'description': request.form.get('description', ''),
                'location': request.form.get('location'),
                'formatted_work_type': request.form.get('formatted_work_type', 'Full-time'),
                'formatted_experience_level': request.form.get('formatted_experience_level', 'Associate'),
                'listed_date': request.form.get('listed_date', ''),
                'listed_time_only': request.form.get('listed_time_only', '')
            }
            
            # Handle job_id - preserve existing if not provided
            if job_id_value:
                job_data['job_id'] = int(job_id_value)
            elif existing_job and existing_job.get('job_id'):
                job_data['job_id'] = existing_job['job_id']
            
            # Handle annual_salary - convert to float or None
            annual_salary_value = request.form.get('annual_salary', '').strip()
            if annual_salary_value:
                try:
                    job_data['annual_salary'] = float(annual_salary_value)
                except ValueError:
                    pass  # Skip if invalid
            
            collection.update_one({'_id': ObjectId(job_id)}, {'$set': job_data})
            flash('Job updated successfully!', 'success')
            return redirect(url_for('admin_blueprint.jobs_list'))
        
        job = collection.find_one({'_id': ObjectId(job_id)})
        if not job:
            flash('Job not found!', 'danger')
            return redirect(url_for('admin_blueprint.jobs_list'))
        
        job = convert_objectid_to_str(job)
        return render_template('admin/job_form.html', job=job, action='edit')
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
        return redirect(url_for('admin_blueprint.jobs_list'))

@blueprint.route('/jobs/delete/<job_id>', methods=['POST'])
def job_delete(job_id):
    check = require_admin()
    if check:
        return check
    
    try:
        collection = MongoDB.get_collection()
        result = collection.delete_one({'_id': ObjectId(job_id)})
        if result.deleted_count > 0:
            flash('Job deleted successfully!', 'success')
        else:
            flash('Job not found!', 'danger')
    except Exception as e:
        flash(f'Error deleting job: {str(e)}', 'danger')
    
    return redirect(url_for('admin_blueprint.jobs_list'))

@blueprint.route('/statistics')
def statistics():
    """Generate statistics charts from MongoDB jobs data"""
    check = require_admin()
    if check:
        return check
    
    try:
        # Get jobs from MongoDB
        collection = MongoDB.get_collection()
        jobs = list(collection.find({}))
        
        if not jobs:
            flash('No jobs data available for statistics', 'warning')
            return render_template('admin/statistics.html')
        
        # Convert to DataFrame
        df = pd.DataFrame(jobs)
        df['annual_salary'] = pd.to_numeric(df['annual_salary'], errors='coerce')
        
        # Create charts directory in Flask static folder
        static_folder = current_app.static_folder
        chart_path = os.path.join(static_folder, 'charts')
        os.makedirs(chart_path, exist_ok=True)
        
        # Fluorescent color theme
        neon = {
            "blue": "#00FFFF",
            "pink": "#FF00FF",
            "green": "#39FF14",
            "yellow": "#FFFF33",
            "orange": "#FF5F1F",
            "purple": "#9400D3"
        }
        
        # 1. SALARY DISTRIBUTION (Histogram)
        plt.figure(figsize=(6, 4))
        salary_data = df['annual_salary'].dropna()
        if len(salary_data) > 0:
            plt.hist(salary_data, bins=20, color=neon["green"], edgecolor=neon["blue"])
            plt.xlabel("Annual Salary", color="black")
            plt.ylabel("Count", color="black")
            plt.xticks(color="black")
            plt.yticks(color="black")
            plt.gca().set_facecolor('white')
            plt.tight_layout()
            plt.savefig(os.path.join(chart_path, "salary_distribution.png"), 
                       facecolor="white", edgecolor='none')
            plt.close()
        
        # 2. SALARY BY EXPERIENCE LEVEL (Bar Chart)
        exp_salary = df.groupby("formatted_experience_level")["annual_salary"].mean().dropna()
        if len(exp_salary) > 0:
            plt.figure(figsize=(6, 4))
            plt.bar(exp_salary.index, exp_salary.values, color=neon["pink"])
            plt.xlabel("Experience Level", color="black")
            plt.ylabel("Avg Salary", color="black")
            plt.xticks(rotation=45, color="black")
            plt.yticks(color="black")
            plt.gca().set_facecolor('white')
            plt.tight_layout()
            plt.savefig(os.path.join(chart_path, "salary_by_experience.png"), 
                       facecolor="white", edgecolor='none')
            plt.close()
        
        # 3. TOP JOB TITLES (Wrapped labels)
        if 'title' in df.columns and df['title'].notna().any():
            title_counts = df['title'].value_counts().head(10)
            if len(title_counts) > 0:
                wrapped_labels = ["\n".join(wrap(str(t), 35)) for t in title_counts.index]
                plt.figure(figsize=(10, 8))
                plt.barh(wrapped_labels, title_counts.values, color=neon["orange"], height=0.6)
                plt.gca().invert_yaxis()
                plt.xlabel("Count", color="black")
                plt.xticks(color="black")
                plt.yticks(color="black")
                plt.gca().set_facecolor('white')
                plt.tight_layout()
                plt.savefig(os.path.join(chart_path, "top_titles.png"), 
                           facecolor="white", edgecolor='none')
                plt.close()
        
        # 4. TOP LOCATIONS
        if 'location' in df.columns and df['location'].notna().any():
            loc_counts = df['location'].value_counts().head(10)
            if len(loc_counts) > 0:
                plt.figure(figsize=(6, 4))
                plt.barh(loc_counts.index, loc_counts.values, color=neon["yellow"])
                plt.gca().invert_yaxis()
                plt.xlabel("Count", color="black")
                plt.xticks(color="black")
                plt.yticks(color="black")
                plt.gca().set_facecolor('white')
                plt.tight_layout()
                plt.savefig(os.path.join(chart_path, "top_locations.png"), 
                           facecolor="white", edgecolor='none')
                plt.close()
        
        # 5. WORK TYPE DONUT CHART
        if 'formatted_work_type' in df.columns and df['formatted_work_type'].notna().any():
            work_counts = df['formatted_work_type'].value_counts()
            if len(work_counts) > 0:
                plt.figure(figsize=(6, 6))
                colors = [neon["green"], neon["pink"], neon["yellow"], neon["blue"], neon["orange"], neon["purple"]]
                colors = colors[:len(work_counts)]
                plt.pie(work_counts.values, labels=work_counts.index, colors=colors,
                        autopct='%1.1f%%', pctdistance=0.85, textprops={'color': "black"})
                centre_circle = plt.Circle((0, 0), 0.70, fc='white')
                fig = plt.gcf()
                fig.gca().add_artist(centre_circle)
                plt.gca().set_facecolor('white')
                plt.tight_layout()
                plt.savefig(os.path.join(chart_path, "work_type_donut.png"), 
                           facecolor="white", edgecolor='none')
                plt.close()
        
        # 6. EXPERIENCE LEVEL DONUT CHART
        if 'formatted_experience_level' in df.columns and df['formatted_experience_level'].notna().any():
            exp_counts = df['formatted_experience_level'].value_counts()
            if len(exp_counts) > 0:
                plt.figure(figsize=(6, 6))
                colors = [neon["orange"], neon["purple"], neon["green"], neon["pink"], neon["yellow"]]
                colors = colors[:len(exp_counts)]
                plt.pie(exp_counts.values, labels=exp_counts.index, colors=colors,
                        autopct='%1.1f%%', pctdistance=0.85, textprops={'color': "black"})
                centre_circle = plt.Circle((0, 0), 0.70, fc='white')
                fig = plt.gcf()
                fig.gca().add_artist(centre_circle)
                plt.title("Experience Level Distribution", color="black", fontsize=16)
                plt.gca().set_facecolor('white')
                plt.tight_layout()
                plt.savefig(os.path.join(chart_path, "experience_donut.png"), 
                           facecolor="white", edgecolor='none')
                plt.close()
        
        return render_template('admin/statistics.html')
        
    except Exception as e:
        flash(f'Error generating statistics: {str(e)}', 'danger')
        return render_template('admin/statistics.html')
