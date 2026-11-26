
import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';

type Status = 'pending' | 'in_progress' | 'completed';
type Priority = 'low' | 'medium' | 'high';

type Employee = {
  id: number;
  name: string;
  is_active: boolean;
};

type Task = {
  id: number;
  title: string;
  description: string | null;
  employee_id: number;
  employee: { id: number; name: string };
  status: Status;
  priority: Priority;
  due_date: string | null;
};

type TaskForm = {
  title: string;
  description: string;
  employee_id: number;
  status: Status;
  priority: Priority;
  due_date: string;
};

type Props = {
  token: string;
  admin: boolean;
};

const columns: { key: Status; label: string }[] = [
  { key: 'pending', label: 'Pending' },
  { key: 'in_progress', label: 'In progress' },
  { key: 'completed', label: 'Completed' }
];

const emptyForm: TaskForm = {
  title: '',
  description: '',
  employee_id: 0,
  status: 'pending',
  priority: 'medium',
  due_date: ''
};

async function request<T>(
  path: string,
  token: string,
  options: RequestInit = {}
): Promise<T> {

  const response = await fetch('/api' + path, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`
    }
  });

  if (!response.ok) {
    const data = await response.json().catch(() => ({}));

    throw new Error(
      typeof data.detail === 'string'
        ? data.detail
        : `Request failed (${response.status})`
    );
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json();
}

export default function TaskBoard({ token, admin }: Props) {

  const [tasks, setTasks] = useState<Task[]>([]);
  const [employees, setEmployees] = useState<Employee[]>([]);
  const [form, setForm] = useState<TaskForm>(emptyForm);
  const [editing, setEditing] = useState<number | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [search, setSearch] = useState('');
  const [priority, setPriority] = useState('');

  async function load() {

    setLoading(true);
    setError('');

    try {

      const taskData = await request<Task[]>(
        '/tasks', token
      );

      const allEmployees: Employee[] = [];
      let page = 1;

      while (true) {

        const result = await request<{
          items: Employee[];
          total_pages: number;
        }>(
          `/employees?page=${page}&limit=100`,
          token
        );

        allEmployees.push(...result.items);

        if (page >= result.total_pages) break;

        page++;
      }

      setTasks(taskData);
      setEmployees(allEmployees);

    } catch (err) {

      setError((err as Error).message);

    } finally {

      setLoading(false);
    }
  }

  useEffect(() => {
    void load();
  }, [token]);

  function openCreate() {

    setEditing(null);

    setForm({
      ...emptyForm,
      employee_id:
        employees.find(e => e.is_active)?.id || 0
    });

    setShowForm(true);
    setError('');
  }

  function openEdit(task: Task) {

    setEditing(task.id);

    setForm({
      title: task.title,
      description: task.description || '',
      employee_id: task.employee_id,
      status: task.status,
      priority: task.priority,
      due_date: task.due_date || ''
    });

    setShowForm(true);
    setError('');
  }

  async function save(event: FormEvent) {

    event.preventDefault();

    setSaving(true);
    setError('');

    try {

      await request(
        editing ? `/tasks/${editing}` : '/tasks',
        token,
        {
          method: editing ? 'PUT' : 'POST',
          body: JSON.stringify({
            ...form,
            description: form.description || null,
            due_date: form.due_date || null
          })
        }
      );

      setShowForm(false);
      await load();

    } catch (err) {

      setError((err as Error).message);

    } finally {

      setSaving(false);
    }
  }

  async function changeStatus(
    taskId: number,
    status: Status
  ) {

    setSaving(true);
    setError('');

    try {

      const updated = await request<Task>(
        `/tasks/${taskId}/status`,
        token,
        {
          method: 'PATCH',
          body: JSON.stringify({ status })
        }
      );

      setTasks(previous =>
        previous.map(task =>
          task.id === taskId ? updated : task
        )
      );

    } catch (err) {

      setError((err as Error).message);

    } finally {

      setSaving(false);
    }
  }

  async function removeTask(taskId: number) {

    if (!window.confirm('Delete this task?')) return;

    setSaving(true);
    setError('');

    try {

      await request(
        `/tasks/${taskId}`,
        token,
        { method: 'DELETE' }
      );

      setTasks(previous =>
        previous.filter(task => task.id !== taskId)
      );

    } catch (err) {

      setError((err as Error).message);

    } finally {

      setSaving(false);
    }
  }

  const completed = tasks.filter(
    task => task.status === 'completed'
  ).length;

  const progress = tasks.length
    ? Math.round(completed / tasks.length * 100)
    : 0;

  const visibleTasks = tasks.filter(task =>
    task.title.toLowerCase().includes(
      search.toLowerCase()
    ) &&
    (!priority || task.priority === priority)
  );

  return (
    <div className="task-module">

      {error && (
        <div className="error" role="alert">
          {error}
        </div>
      )}

      <div className="metrics">

        {[
          ['Total tasks', tasks.length],
          ['Pending', tasks.filter(
            t => t.status === 'pending'
          ).length],
          ['In progress', tasks.filter(
            t => t.status === 'in_progress'
          ).length],
          ['Completed', completed]
        ].map(([label, value]) => (
          <div className="panel" key={label}>
            <small>{label}</small>
            <h2>{value}</h2>
          </div>
        ))}

      </div>

      <section className="panel">

        <div className="toolbar">
          <h2>Task completion</h2>
          <strong>{progress}%</strong>
        </div>

        <div className="task-progress">
          <div style={{ width: `${progress}%` }} />
        </div>

      </section>

      <section className="panel">

        <div className="toolbar">
          <h2>Task board</h2>
          <button
            onClick={openCreate}
            disabled={saving || loading}
          >
            + New task
          </button>
        </div>

        <div className="filters">

          <input
            placeholder="Search tasks"
            value={search}
            onChange={e => setSearch(e.target.value)}
          />

          <select
            value={priority}
            onChange={e => setPriority(e.target.value)}
          >
            <option value="">All priorities</option>
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
          </select>

          <button
            className="secondary"
            onClick={load}
            disabled={loading || saving}
          >
            Refresh tasks
          </button>

        </div>

        {loading ? (
          <p>Loading tasks...</p>
        ) : (

          <div className="kanban">

            {columns.map(column => {

              const items = visibleTasks.filter(
                task => task.status === column.key
              );

              return (

                <div
                  className={`kanban-column ${column.key}`}
                  key={column.key}
                >

                  <div className="toolbar">
                    <h3>{column.label}</h3>
                    <span>{items.length}</span>
                  </div>

                  {!items.length && <small>No tasks</small>}

                  {items.map(task => (

                    <article
                      className="task-card"
                      key={task.id}
                    >

                      <span className={
                        `task-priority ${task.priority}`
                      }>
                        {task.priority}
                      </span>

                      <h3>{task.title}</h3>

                      <p>{task.description}</p>

                      <small>
                        Assigned to: {task.employee.name}
                      </small>

                      <small>
                        Due: {task.due_date || 'Not set'}
                      </small>

                      <select
                        aria-label={`Status of ${task.title}`}
                        value={task.status}
                        disabled={saving}
                        onChange={e => changeStatus(
                          task.id,
                          e.target.value as Status
                        )}
                      >
                        {columns.map(c => (
                          <option key={c.key} value={c.key}>
                            {c.label}
                          </option>
                        ))}
                      </select>

                      <div className="toolbar">

                        <button
                          className="link"
                          onClick={() => openEdit(task)}
                          disabled={saving}
                        >
                          Edit
                        </button>

                        {admin && (
                          <button
                            className="link danger"
                            onClick={() => removeTask(task.id)}
                            disabled={saving}
                          >
                            Delete
                          </button>
                        )}

                      </div>

                    </article>

                  ))}

                </div>
              );
            })}

          </div>
        )}

      </section>

      {showForm && (

        <div className="overlay">

          <form
            className="panel modal"
            onSubmit={save}
          >

            <h2>
              {editing ? 'Edit task' : 'Create task'}
            </h2>

            {error && (
              <div className="error">{error}</div>
            )}

            <label>
              Title
              <input
                required
                minLength={3}
                maxLength={200}
                value={form.title}
                onChange={e => setForm({
                  ...form,
                  title: e.target.value
                })}
              />
            </label>

            <label>
              Description
              <textarea
                maxLength={2000}
                value={form.description}
                onChange={e => setForm({
                  ...form,
                  description: e.target.value
                })}
              />
            </label>

            <label>
              Assign employee
              <select
                required
                value={form.employee_id || ''}
                onChange={e => setForm({
                  ...form,
                  employee_id: Number(e.target.value)
                })}
              >
                <option value="">Select employee</option>

                {employees.filter(e =>
                  e.is_active || e.id === form.employee_id
                ).map(e => (
                  <option
                    key={e.id}
                    value={e.id}
                    disabled={!e.is_active}
                  >
                    {e.name}
                  </option>
                ))}

              </select>
            </label>

            <label>
              Priority
              <select
                value={form.priority}
                onChange={e => setForm({
                  ...form,
                  priority: e.target.value as Priority
                })}
              >
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
              </select>
            </label>

            <label>
              Status
              <select
                value={form.status}
                onChange={e => setForm({
                  ...form,
                  status: e.target.value as Status
                })}
              >
                {columns.map(c => (
                  <option key={c.key} value={c.key}>
                    {c.label}
                  </option>
                ))}
              </select>
            </label>

            <label>
              Due date
              <input
                type="date"
                value={form.due_date}
                onChange={e => setForm({
                  ...form,
                  due_date: e.target.value
                })}
              />
            </label>

            <div className="toolbar">

              <button
                type="button"
                className="secondary"
                disabled={saving}
                onClick={() => setShowForm(false)}
              >
                Cancel
              </button>

              <button disabled={saving}>
                {saving ? 'Saving...' : 'Save task'}
              </button>

            </div>

          </form>

        </div>
      )}

    </div>
  );
}
