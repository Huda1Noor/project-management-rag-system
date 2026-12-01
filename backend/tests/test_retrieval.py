from datetime import date,timedelta
import pytest
from app.models import Project,Task,TeamMember
from app.rag import structured_retriever as sr

def test_all_retrieval_functions(db_session):
    db = db_session
    member=TeamMember(full_name='Amna'); p=Project(name='Website Redesign',status='on_hold'); p2=Project(name='Empty Project')
    db.add_all([member,p,p2]); db.flush()
    db.add(Task(project_id=p.id,title='Late task',assignee_id=member.id,due_date=date.today()-timedelta(days=3),status='todo'))
    db.commit()
    assert sr.project_by_name(db,'Website')[0]['source_ref']==f'project:{p.id}'
    assert sr.projects_without_tasks(db)[0]['id']==p2.id
    assert sr.overdue_tasks(db,assignee_name='Amna')[0]['source_ref'].startswith('task:')
    assert sr.member_with_most_pending_tasks(db)['assignee_name']=='Amna'
    stats=sr.project_statistics(db)
    assert stats['on_hold']==1 and stats['planned']==1 and stats['total']==2
    assert isinstance(sr.tasks_by_status(db,'todo')[0],dict)
