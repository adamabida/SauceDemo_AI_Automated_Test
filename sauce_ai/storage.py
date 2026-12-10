'SQLite storage for cases, requirements, reviews, and execution history.'
import json
import sqlite3
from datetime import datetime, timezone
from .catalog import STORIES, reference_cases, CATALOG
from .config import DATA
from .validation import validate_case, validate_stories, digest, story_digest, automation_digest


def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


class Store:
    def __init__(self, path=None):
        self.path = str(path or DATA / 'platform.sqlite3')
        if path is None:
            DATA.mkdir(parents=True,exist_ok=True)
        with self.connect() as db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, body TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS cases (id TEXT PRIMARY KEY, body TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, body TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS audit (id INTEGER PRIMARY KEY, at TEXT, action TEXT, body TEXT);
            ''')
            db.execute('INSERT OR IGNORE INTO settings VALUES (?,?)',('stories',json.dumps(STORIES,ensure_ascii=False)))

    def connect(self):
        return sqlite3.connect(self.path,timeout=30)

    def stories(self):
        with self.connect() as db:
            return json.loads(db.execute('SELECT body FROM settings WHERE key=?',('stories',)).fetchone()[0])

    def save_stories(self, stories):
        validate_stories(stories)
        with self.connect() as db:
            db.execute('UPDATE settings SET body=? WHERE key=?',(json.dumps(stories,ensure_ascii=False),'stories'))
            db.execute('INSERT INTO audit(at,action,body) VALUES (?,?,?)',(now(),'requirements_edited',digest(stories)))

    def cases(self):
        with self.connect() as db:
            return [json.loads(row[0]) for row in db.execute('SELECT body FROM cases ORDER BY id')]

    def save_cases(self,cases,action='import'):
        stories=self.stories()
        checked=[]
        for case in cases:
            validate_case(case,stories)
                                                                                    
            clean={k:v for k,v in case.items() if k not in ('reviewer','reviewed_at','contract_hash','requirements_hash')}
            clean['status']='draft'
            checked.append(clean)
        if len({c['id'] for c in checked}) != len(checked):
            raise ValueError('Duplicate IDs.')
        with self.connect() as db:
            for case in checked:
                db.execute('INSERT INTO cases VALUES (?,?) ON CONFLICT(id) DO UPDATE SET body=excluded.body',
                           (case['id'],json.dumps(case,ensure_ascii=False)))
            db.execute('INSERT INTO audit(at,action,body) VALUES (?,?,?)',(now(),action,json.dumps([c['id'] for c in checked])))

    def seed(self):
        existing={c['id'] for c in self.cases()}
        new=[c for c in reference_cases() if c['id'] not in existing]
        if new:
            self.save_cases(new,'reference_import')
        return len(new)

    def review(self,ids,reviewer,approve=True,semantic_confirmed=False):
        if not isinstance(reviewer,str) or not reviewer.strip():
            raise ValueError('The reviewer name is required.')
        if approve and not semantic_confirmed:
            raise ValueError('Compare steps and expected results with the contract before approval.')
        cases={c['id']:c for c in self.cases()}
        stories=self.stories()
        if not ids or any(i not in cases for i in ids):
            raise ValueError('Invalid test case selection.')
        with self.connect() as db:
            for cid in ids:
                c=cases[cid]
                validate_case(c,stories)
                c.update(status='approved' if approve else 'rejected', reviewer=reviewer.strip(),reviewed_at=now(),
                         requirements_hash=story_digest(c['user_story_id'],stories),
                         contract_hash=automation_digest(c.get('automation_id')))
                db.execute('UPDATE cases SET body=? WHERE id=?',(json.dumps(c,ensure_ascii=False),cid))
            db.execute('INSERT INTO audit(at,action,body) VALUES (?,?,?)',
                       (now(),'approve' if approve else 'reject',json.dumps({'ids':ids,'reviewer':reviewer})))

    def save_run(self,run):
        with self.connect() as db:
            db.execute('INSERT INTO runs VALUES (?,?) ON CONFLICT(id) DO UPDATE SET body=excluded.body',
                       (run['id'],json.dumps(run,ensure_ascii=False)))

    def runs(self):
        with self.connect() as db:
            return [json.loads(r[0]) for r in db.execute('SELECT body FROM runs ORDER BY id DESC')]

    def audit(self):
        with self.connect() as db:
            return [dict(zip(('at','action','body'),r)) for r in db.execute('SELECT at,action,body FROM audit ORDER BY id DESC')]
