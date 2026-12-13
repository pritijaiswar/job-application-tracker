import sqlite3
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)
STATUSES = ["Applied", "Interview", "Selected", "Rejected"]

def run_query(sql, values=()):
    con = sqlite3.connect("jobs.db")
    rows = con.execute(sql, values).fetchall()
    con.commit()
    con.close()
    return rows

run_query("""CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY, company TEXT, role TEXT, date TEXT, status TEXT)""")

PAGE = """
<style>
  body { font-family: Arial, sans-serif; max-width: 850px; margin: 30px auto; background: #f4f6fb; }
  h1 { color: #1f3a93; }
  input, select, button { padding: 8px; border-radius: 5px; border: 1px solid #bbb; }
  button { background: #1f3a93; color: white; cursor: pointer; }
  table { width: 100%; border-collapse: collapse; background: white; }
  th { background: #1f3a93; color: white; }
  td, th { border: 1px solid #ddd; text-align: left; }
  td form { margin: 0; }
</style>
<h1>My Job Application Tracker</h1>
<p>
  Total: {{ jobs|length }}
  {% for s in statuses %}
    | {{ s }}: {{ jobs|selectattr('4', 'equalto', s)|list|length }}
  {% endfor %}
</p>
<form method="post">
  <input name="company" placeholder="Company name" required>
  <input name="role" placeholder="Job role" required>
  <input name="date" type="date" required>
  <select name="status">
    {% for s in statuses %}<option>{{ s }}</option>{% endfor %}
  </select>
  <button>Add</button>
</form>
<br>
<table cellpadding="8">
  <tr><th>Company</th><th>Role</th><th>Date</th><th>Status</th><th>Delete</th></tr>
  {% for job in jobs %}
  <tr>
    <td>{{ job[1] }}</td><td>{{ job[2] }}</td><td>{{ job[3] }}</td>
    <td>
      <form method="post" action="/update/{{ job[0] }}">
        <select name="status" onchange="this.form.submit()">
          {% for s in statuses %}
          <option {% if s == job[4] %}selected{% endif %}>{{ s }}</option>
          {% endfor %}
        </select>
      </form>
    </td>
    <td>
      <form method="post" action="/delete/{{ job[0] }}">
        <button onclick="return confirm('Delete this entry?')">Delete</button>
      </form>
    </td>
  </tr>
  {% endfor %}
</table>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        f = request.form
        run_query("INSERT INTO jobs (company, role, date, status) VALUES (?, ?, ?, ?)",
                  (f["company"], f["role"], f["date"], f["status"]))
        return redirect("/")
    return render_template_string(PAGE, jobs=run_query("SELECT * FROM jobs"), statuses=STATUSES)

@app.route("/update/<int:job_id>", methods=["POST"])
def update(job_id):
    run_query("UPDATE jobs SET status = ? WHERE id = ?", (request.form["status"], job_id))
    return redirect("/")

@app.route("/delete/<int:job_id>", methods=["POST"])
def delete(job_id):
    run_query("DELETE FROM jobs WHERE id = ?", (job_id,))
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)