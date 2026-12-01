from datetime import date,timedelta

def seed(client):
    m=client.post('/api/team-members',json={'full_name':'Amna Iftikhar','email':'amna@example.com'}).json()
    p=client.post('/api/projects',json={'name':'Website Redesign','status':'active'}).json()
    t=client.post('/api/tasks',json={'project_id':p['id'],'title':'Fix navigation','description':'Update menu','assignee_id':m['id'],'priority':'high','status':'in_progress','due_date':(date.today()-timedelta(days=1)).isoformat()}).json()
    return m,p,t

def test_project_task_crud_and_progress(client):
    m,p,t=seed(client)
    assert t['assignee_name']=='Amna Iftikhar'
    assert client.patch(f"/api/tasks/{t['id']}",json={'status':'completed'}).status_code==200
    assert client.get(f"/api/projects/{p['id']}").json()['progress']==100
    assert client.patch(f"/api/tasks/{t['id']}",json={'status':'todo'}).status_code==200
    assert client.get(f"/api/projects/{p['id']}").json()['progress']==0

def test_null_patch_returns_422_not_500(client):
    _,_,t=seed(client)
    for payload in ({'title':None},{'status':None},{'priority':None},{'project_id':None}):
        assert client.patch(f"/api/tasks/{t['id']}",json=payload).status_code==422

def test_missing_resources_and_invalid_assignment(client):
    assert client.get('/api/tasks/9999').status_code==404
    assert client.patch('/api/projects/9999',json={'name':'Missing'}).status_code==404
    assert client.post('/api/tasks',json={'project_id':1,'title':'Bad assignee','assignee_id':999}).status_code==404

def test_filters_archive_and_pagination(client):
    _,p,t=seed(client)
    assert len(client.get('/api/tasks?search=menu').json())==1
    assert len(client.get('/api/tasks?overdue=true').json())==1
    assert len(client.get('/api/tasks?assignee_name=Amna').json())==1
    assert client.post(f"/api/projects/{p['id']}/archive").status_code==200
    assert client.get('/api/projects').json()==[]
    assert len(client.get('/api/projects?archived=true').json())==1

def test_member_duplicate_email_and_deactivation(client):
    m=client.post('/api/team-members',json={'full_name':'Member','email':'m@example.com'}).json()
    assert client.post('/api/team-members',json={'full_name':'Duplicate','email':'m@example.com'}).status_code==409
    client.patch(f"/api/team-members/{m['id']}",json={'is_active':False})
    p=client.post('/api/projects',json={'name':'P'}).json()
    assert client.post('/api/tasks',json={'project_id':p['id'],'title':'T','assignee_id':m['id']}).status_code==400
