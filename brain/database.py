import sqlite3

DDL = """
create table if not exists notes(id text primary key,path text unique,title text,kind text,meta text,body text,hash text,mtime integer);
create table if not exists chunks(id integer primary key,note text references notes on delete cascade,section text,content text);
create index if not exists chunks_note on chunks(note);
create table if not exists edges(src text references notes on delete cascade,dst text references notes on delete cascade,relation text,primary key(src,dst,relation));
create table if not exists models(id text primary key references notes on delete cascade,data text);
create table if not exists tasks(id text primary key,state text,history text,result text);
create table if not exists runs(id integer primary key,task text references tasks,agent text,attempt int,output text);
create table if not exists decisions(id text primary key,task text references tasks,reason text);
create table if not exists feedback(id text primary key,task text references tasks);
create table if not exists proposals(id text primary key,feedback text references feedback,lesson text,status text,revision text);
create table if not exists approvals(id integer primary key,proposal text references proposals,action text,stamp text);
create table if not exists audit(id integer primary key,action text,ref text,stamp text);
"""


def connect(p):
    db = sqlite3.connect(p, check_same_thread=False)
    db.row_factory = sqlite3.Row
    db.execute("pragma foreign_keys=on")
    if db.execute("pragma user_version").fetchone()[0] > 1:
        raise ValueError("Unsupported schema")
    db.executescript(DDL + "pragma user_version=1;")
    try:
        db.execute("create virtual table if not exists ft using fts5(title,content)")
    except sqlite3.OperationalError:
        return db, False
    return db, True
