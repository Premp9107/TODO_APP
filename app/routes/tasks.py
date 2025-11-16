from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app import db
from app.models import Task
from math import ceil
from datetime import datetime

# Blueprint with URL prefix
tasks_bp = Blueprint("tasks", __name__, url_prefix="/tasks")

# Require login for all task routes
@tasks_bp.before_request
def require_login():
    if "user" not in session:
        return redirect(url_for("auth.login"))

# ---------------------------------------------------------
# VIEW TASKS (with search, filter, pagination, progress bar)
# ---------------------------------------------------------
@tasks_bp.route("/", methods=["GET"])
def view_task():
    q = request.args.get("q", "").strip()
    category_filter = request.args.get("category", "")
    priority_filter = request.args.get("priority", "")

    # pagination
    try:
        page = int(request.args.get("page", 1))
        if page < 1:
            page = 1
    except ValueError:
        page = 1

    per_page = 7
    base_query = Task.query

    # Filters
    if q:
        base_query = base_query.filter(Task.title.contains(q))
    if category_filter:
        base_query = base_query.filter(Task.category == category_filter)
    if priority_filter:
        base_query = base_query.filter(Task.priority == priority_filter)

    total = base_query.count()
    total_pages = max(1, ceil(total / per_page))

    # Fetch tasks
    tasks = (base_query.order_by(Task.created_at.desc())
             .offset((page - 1) * per_page)
             .limit(per_page)
             .all())

    # Progress bar data
    completed = Task.query.filter_by(status="Done").count()
    total_tasks = Task.query.count()
    progress = int((completed / total_tasks) * 100) if total_tasks > 0 else 0

    return render_template(
        "tasks.html",
        tasks=tasks,
        q=q,
        category_filter=category_filter,
        priority_filter=priority_filter,
        page=page,
        total_pages=total_pages,
        completed=completed,
        total_tasks=total_tasks,
        progress=progress
    )

# ---------------------------------------------------------
# ADD TASK
# ---------------------------------------------------------
@tasks_bp.route("/add", methods=["POST"])
def add_task():
    title = request.form.get("title", "").strip()
    priority = request.form.get("priority", "Medium")
    category = request.form.get("category", "General")
    deadline = request.form.get("deadline")

    # Convert deadline to date object
    if deadline:
        deadline = datetime.strptime(deadline, "%Y-%m-%d").date()
    else:
        deadline = None

    if title:
        new_task = Task(
            title=title,
            priority=priority,
            category=category,
            deadline=deadline,
        )
        db.session.add(new_task)
        db.session.commit()
        flash("Task added!", "success")
    else:
        flash("Please enter a task title", "danger")

    return redirect(url_for("tasks.view_task"))

# ---------------------------------------------------------
# TOGGLE STATUS (Pending → Working → Done)
# ---------------------------------------------------------
@tasks_bp.route("/toggle/<int:task_id>", methods=["POST"])
def toggle_status(task_id):
    task = Task.query.get(task_id)
    if task:
        states = ["Pending", "Working", "Done"]
        task.status = states[(states.index(task.status) + 1) % 3]
        db.session.commit()
    return redirect(url_for("tasks.view_task"))

# ---------------------------------------------------------
# DELETE TASK
# ---------------------------------------------------------
@tasks_bp.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    task = Task.query.get(task_id)
    if task:
        db.session.delete(task)
        db.session.commit()
        flash("Task deleted", "info")
    return redirect(url_for("tasks.view_task"))

# ---------------------------------------------------------
# EDIT TASK
# ---------------------------------------------------------
@tasks_bp.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):
    task = Task.query.get(task_id)

    if request.method == "POST":
        task.title = request.form.get("title")
        task.priority = request.form.get("priority")
        task.category = request.form.get("category")
        deadline = request.form.get("deadline")

        if deadline:
            task.deadline = datetime.strptime(deadline, "%Y-%m-%d").date()

        db.session.commit()
        flash("Task updated!", "success")
        return redirect(url_for("tasks.view_task"))

    return render_template("edit_task.html", task=task)

# ---------------------------------------------------------
# CLEAR ALL TASKS
# ---------------------------------------------------------
@tasks_bp.route("/clear", methods=["POST"])
def clear_tasks():
    Task.query.delete()
    db.session.commit()
    flash("All tasks cleared", "info")
    return redirect(url_for("tasks.view_task"))

# ---------------------------------------------------------
# MARK ALL DONE
# ---------------------------------------------------------
@tasks_bp.route("/mark_all_done", methods=["POST"])
def mark_all_done():
    tasks = Task.query.all()
    for t in tasks:
        t.status = "Done"
    db.session.commit()
    flash("All tasks marked as Done!", "success")
    return redirect(url_for("tasks.view_task"))
