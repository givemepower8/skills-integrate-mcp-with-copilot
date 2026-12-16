"""
High School Management System API

A super simple FastAPI application that allows students to view and sign up
for extracurricular activities at Mergington High School.
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
import os
from pathlib import Path
from collections import Counter
from datetime import datetime

app = FastAPI(title="Mergington High School API",
              description="API for viewing and signing up for extracurricular activities")

# Mount the static files directory
current_dir = Path(__file__).parent
app.mount("/static", StaticFiles(directory=os.path.join(Path(__file__).parent,
          "static")), name="static")

# In-memory activity database
activities = {
    "Chess Club": {
        "description": "Learn strategies and compete in chess tournaments",
        "schedule": "Fridays, 3:30 PM - 5:00 PM",
        "max_participants": 12,
        "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
    },
    "Programming Class": {
        "description": "Learn programming fundamentals and build software projects",
        "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
        "max_participants": 20,
        "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
    },
    "Gym Class": {
        "description": "Physical education and sports activities",
        "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
        "max_participants": 30,
        "participants": ["john@mergington.edu", "olivia@mergington.edu"]
    },
    "Soccer Team": {
        "description": "Join the school soccer team and compete in matches",
        "schedule": "Tuesdays and Thursdays, 4:00 PM - 5:30 PM",
        "max_participants": 22,
        "participants": ["liam@mergington.edu", "noah@mergington.edu"]
    },
    "Basketball Team": {
        "description": "Practice and play basketball with the school team",
        "schedule": "Wednesdays and Fridays, 3:30 PM - 5:00 PM",
        "max_participants": 15,
        "participants": ["ava@mergington.edu", "mia@mergington.edu"]
    },
    "Art Club": {
        "description": "Explore your creativity through painting and drawing",
        "schedule": "Thursdays, 3:30 PM - 5:00 PM",
        "max_participants": 15,
        "participants": ["amelia@mergington.edu", "harper@mergington.edu"]
    },
    "Drama Club": {
        "description": "Act, direct, and produce plays and performances",
        "schedule": "Mondays and Wednesdays, 4:00 PM - 5:30 PM",
        "max_participants": 20,
        "participants": ["ella@mergington.edu", "scarlett@mergington.edu"]
    },
    "Math Club": {
        "description": "Solve challenging problems and participate in math competitions",
        "schedule": "Tuesdays, 3:30 PM - 4:30 PM",
        "max_participants": 10,
        "participants": ["james@mergington.edu", "benjamin@mergington.edu"]
    },
    "Debate Team": {
        "description": "Develop public speaking and argumentation skills",
        "schedule": "Fridays, 4:00 PM - 5:30 PM",
        "max_participants": 12,
        "participants": ["charlotte@mergington.edu", "henry@mergington.edu"]
    }
}


@app.get("/")
def root():
    return RedirectResponse(url="/static/index.html")


@app.get("/activities")
def get_activities():
    return activities


@app.post("/activities/{activity_name}/signup")
def signup_for_activity(activity_name: str, email: str):
    """Sign up a student for an activity"""
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Get the specific activity
    activity = activities[activity_name]

    # Validate student is not already signed up
    if email in activity["participants"]:
        raise HTTPException(
            status_code=400,
            detail="Student is already signed up"
        )

    # Add student
    activity["participants"].append(email)
    return {"message": f"Signed up {email} for {activity_name}"}


@app.delete("/activities/{activity_name}/unregister")
def unregister_from_activity(activity_name: str, email: str):
    """Unregister a student from an activity"""
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Get the specific activity
    activity = activities[activity_name]

    # Validate student is signed up
    if email not in activity["participants"]:
        raise HTTPException(
            status_code=400,
            detail="Student is not signed up for this activity"
        )

    # Remove student
    activity["participants"].remove(email)
    return {"message": f"Unregistered {email} from {activity_name}"}


# ==================== ADMIN DASHBOARD ENDPOINTS ====================

@app.get("/admin/dashboard/overview")
def get_dashboard_overview(admin_key: str = Query(None)):
    """Get overall statistics for the admin dashboard"""
    # Simple admin authentication check
    if admin_key != "admin_secret_key":
        raise HTTPException(status_code=403, detail="Unauthorized access")
    
    # Calculate statistics
    all_participants = []
    for activity in activities.values():
        all_participants.extend(activity["participants"])
    
    unique_students = len(set(all_participants))
    total_activities = len(activities)
    total_registrations = len(all_participants)
    
    # Calculate average participants per activity
    avg_participants = total_registrations / total_activities if total_activities > 0 else 0
    
    return {
        "total_activities": total_activities,
        "total_unique_students": unique_students,
        "total_registrations": total_registrations,
        "average_participants_per_activity": round(avg_participants, 2),
        "timestamp": datetime.now().isoformat()
    }


@app.get("/admin/dashboard/activity-stats")
def get_activity_statistics(admin_key: str = Query(None)):
    """Get detailed statistics for each activity"""
    if admin_key != "admin_secret_key":
        raise HTTPException(status_code=403, detail="Unauthorized access")
    
    activity_stats = []
    for activity_name, activity_data in activities.items():
        participant_count = len(activity_data["participants"])
        availability = activity_data["max_participants"] - participant_count
        
        activity_stats.append({
            "name": activity_name,
            "current_participants": participant_count,
            "max_capacity": activity_data["max_participants"],
            "available_slots": availability,
            "occupancy_percentage": round((participant_count / activity_data["max_participants"]) * 100, 1),
            "schedule": activity_data["schedule"],
            "description": activity_data["description"]
        })
    
    # Sort by occupancy percentage descending
    activity_stats.sort(key=lambda x: x["occupancy_percentage"], reverse=True)
    
    return {
        "activities": activity_stats,
        "total_count": len(activity_stats)
    }


@app.get("/admin/dashboard/popular-activities")
def get_popular_activities(admin_key: str = Query(None), limit: int = Query(5)):
    """Get the most popular activities by participation"""
    if admin_key != "admin_secret_key":
        raise HTTPException(status_code=403, detail="Unauthorized access")
    
    popular = []
    for activity_name, activity_data in activities.items():
        popular.append({
            "name": activity_name,
            "participants": len(activity_data["participants"]),
            "occupancy_percentage": round((len(activity_data["participants"]) / activity_data["max_participants"]) * 100, 1)
        })
    
    # Sort by participant count descending
    popular.sort(key=lambda x: x["participants"], reverse=True)
    
    return {
        "top_activities": popular[:limit],
        "timestamp": datetime.now().isoformat()
    }


@app.get("/admin/dashboard/student-participation")
def get_student_participation_distribution(admin_key: str = Query(None)):
    """Get distribution of student participation across activities"""
    if admin_key != "admin_secret_key":
        raise HTTPException(status_code=403, detail="Unauthorized access")
    
    # Count how many activities each student participates in
    student_participation = {}
    for activity_data in activities.values():
        for email in activity_data["participants"]:
            student_participation[email] = student_participation.get(email, 0) + 1
    
    # Create distribution
    participation_counts = Counter(student_participation.values())
    distribution = [
        {
            "activity_count": count,
            "student_count": num_students
        }
        for count, num_students in sorted(participation_counts.items())
    ]
    
    return {
        "distribution": distribution,
        "average_activities_per_student": round(sum(student_participation.values()) / len(student_participation), 2) if student_participation else 0,
        "total_unique_students": len(student_participation)
    }


@app.get("/admin/dashboard/export")
def export_dashboard_data(admin_key: str = Query(None)):
    """Export complete dashboard data"""
    if admin_key != "admin_secret_key":
        raise HTTPException(status_code=403, detail="Unauthorized access")
    
    # Compile all analytics data
    all_participants = []
    for activity in activities.values():
        all_participants.extend(activity["participants"])
    
    export_data = {
        "export_timestamp": datetime.now().isoformat(),
        "summary": {
            "total_activities": len(activities),
            "total_unique_students": len(set(all_participants)),
            "total_registrations": len(all_participants)
        },
        "activities_detail": []
    }
    
    for activity_name, activity_data in activities.items():
        export_data["activities_detail"].append({
            "name": activity_name,
            "description": activity_data["description"],
            "schedule": activity_data["schedule"],
            "max_capacity": activity_data["max_participants"],
            "current_participants": len(activity_data["participants"]),
            "participants_list": activity_data["participants"]
        })
    
    return export_data

