import os
from flask import Flask, request, session, redirect, render_template, abort, make_response
import psycopg
from psycopg.rows import dict_row
from werkzeug.security import generate_password_hash, check_password_hash
app=Flask(__name__)
app.secret_key=os.environ['SECRET_KEY']
def db(): return psycopg.connect(os.environ['DATABASE_URL'],row_factory=dict_row)
@app.cli.command('seed')
def seed():
 with db() as c:
  c.execute('CREATE TABLE IF NOT EXISTS users (id serial primary key, username text unique, password text, role text)')
  c.execute('CREATE TABLE IF NOT EXISTS cases (id serial primary key, title text, owner integer, status text, notes text)')
  c.execute('CREATE TABLE IF NOT EXISTS evidence (id serial primary key, case_id integer, description text, custody text)')
  c.execute('CREATE TABLE IF NOT EXISTS audit (id serial primary key, event text)')
  for u,r in [('officer','officer'),('officer2','officer'),('senior','senior'),('evidence','evidence'),('admin','admin')]:
   c.execute('INSERT INTO users(username,password,role) VALUES (%s,%s,%s) ON CONFLICT DO NOTHING',(u,generate_password_hash('Training-'+u+'-2026'),r))
  if not c.execute('SELECT id FROM cases LIMIT 1').fetchone():
   for title,owner in [('Fictional financial fraud',1),('Synthetic vehicle theft',2),('Digital evidence review',1)]:
    c.execute('INSERT INTO cases(title,owner,status,notes) VALUES (%s,%s,%s,%s)',(title,owner,'Open','Synthetic investigation record'))
   c.execute("INSERT INTO evidence(case_id,description,custody) VALUES (1,'Mock evidence photograph','Evidence room')")
 print('Seeded synthetic records')
@app.route('/login',methods=['GET','POST'])
def login():
 if request.method=='POST':
  with db() as c: u=c.execute('SELECT * FROM users WHERE username=%s',(request.form['username'],)).fetchone()
  if u and check_password_hash(u['password'],request.form['password']):
   session.update(uid=u['id'],role=u['role'],username=u['username']); return redirect('/')
  return render_template('page.html',login=True,error='Invalid credentials'),401
 return render_template('page.html',login=True)
@app.route('/logout')
def logout(): session.clear(); return redirect('/login')
@app.before_request
def guard():
 if request.endpoint not in ('login','static') and not session.get('uid'): return redirect('/login')
@app.route('/')
def index():
 with db() as c: rows=c.execute('SELECT * FROM cases WHERE owner=%s OR %s IN (\'admin\',\'senior\')',(session['uid'],session['role'])).fetchall()
 return render_template('page.html',title='Investigation dashboard',rows=rows)
@app.route('/case/<int:id>',methods=['GET','POST'])
def case(id):
 with db() as c:
  row=c.execute('SELECT * FROM cases WHERE id=%s',(id,)).fetchone()
  if not row: abort(404)
  if request.method=='POST':
   c.execute('UPDATE cases SET notes=%s WHERE id=%s',(request.form['notes'],id)); return redirect('/case/'+str(id))
 return render_template('page.html',title=row['title'],case=row)
@app.route('/evidence')
def evidence():
 with db() as c: rows=c.execute('SELECT * FROM evidence').fetchall()
 return render_template('page.html',title='Evidence register',records=rows)
@app.route('/search')
def search():
 q=request.args.get('q','')
 with db() as c: rows=c.execute('SELECT * FROM cases WHERE title ILIKE %s',('%'+q+'%',)).fetchall()
 return render_template('page.html',title='Search results',rows=rows)
@app.route('/about')
def about(): return render_template('page.html',title='CIMS training build',message='Synthetic data only. Flask / PostgreSQL training deployment.')
