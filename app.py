from flask import Flask, render_template, request, redirect
import json
import os

app = Flask(__name__)

# Global data structures
tasks = []
next_id = 1
TASKS_FILE = 'tasks.json'

def load_tasks():
    """Load tasks from tasks.json file on startup."""
    global tasks, next_id
    if os.path.exists(TASKS_FILE):
        try:
            with open(TASKS_FILE, 'r') as f:
                tasks = json.load(f)
                # Set next_id based on highest existing task ID
                if tasks:
                    next_id = max(task['id'] for task in tasks) + 1
                else:
                    next_id = 1
        except (json.JSONDecodeError, IOError):
            tasks = []
            next_id = 1
    else:
        tasks = []
        next_id = 1

def save_tasks():
    """Save current tasks list to tasks.json file."""
    with open(TASKS_FILE, 'w') as f:
        json.dump(tasks, f, indent=2)

def add_task(text):
    """Create a new task with auto-incremented ID and done=False."""
    global next_id
    task = {
        'id': next_id,
        'text': text,
        'done': False
    }
    tasks.append(task)
    next_id += 1
    save_tasks()
    return task

def complete_task(id):
    """Find task by ID, set done=True, return True if found."""
    for task in tasks:
        if task['id'] == id:
            task['done'] = True
            save_tasks()
            return True
    return False

def delete_task(id):
    """Find task by ID, remove it from tasks list, return True if found."""
    global tasks
    for i, task in enumerate(tasks):
        if task['id'] == id:
            tasks.pop(i)
            save_tasks()
            return True
    return False

def edit_task(id, new_text):
    """Find task by ID, update its text field, return True if found."""
    for task in tasks:
        if task['id'] == id:
            task['text'] = new_text
            save_tasks()
            return True
    return False

@app.route('/')
def index():
    return render_template('index.html', tasks=tasks)

@app.route('/add', methods=['POST'])
def add():
    text = request.form.get('text', '').strip()
    if text:
        add_task(text)
    return redirect('/')

@app.route('/complete/<int:id>')
def complete(id):
    complete_task(id)
    return redirect('/')

@app.route('/delete/<int:id>')
def delete(id):
    delete_task(id)
    return redirect('/')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    # Find the task
    task = None
    for t in tasks:
        if t['id'] == id:
            task = t
            break
    
    if task is None:
        return redirect('/')
    
    if request.method == 'POST':
        new_text = request.form.get('text', '').strip()
        if new_text:
            edit_task(id, new_text)
        return redirect('/')
    
    return render_template('edit.html', task=task)

if __name__ == '__main__':
    load_tasks()
    app.run(debug=True)
