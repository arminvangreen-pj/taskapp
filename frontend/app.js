const API = '/api';

const form   = document.getElementById('task-form');
const input  = document.getElementById('title');
const list   = document.getElementById('tasks');
const msg    = document.getElementById('msg');
const health = document.getElementById('health');

async function loadHealth() {
  try {
    const r = await fetch(`${API}/health`);
    const j = await r.json();
    health.textContent = `${j.status} (${j.time})`;
  } catch (e) {
    health.textContent = 'недоступен';
  }
}

async function loadTasks() {
  try {
    const r = await fetch(`${API}/tasks`);
    const j = await r.json();
    render(j.tasks || []);
  } catch (e) {
    msg.textContent = 'Ошибка загрузки списка задач';
  }
}

function render(tasks) {
  list.innerHTML = '';
  if (!tasks.length) {
    const li = document.createElement('li');
    li.textContent = 'Задач пока нет';
    li.style.color = '#7a8594';
    list.appendChild(li);
    return;
  }
  tasks.forEach(t => {
    const li = document.createElement('li');
    li.textContent = `${t.id}. ${t.title}`;
    list.appendChild(li);
  });
}

form.addEventListener('submit', async (ev) => {
  ev.preventDefault();
  msg.textContent = '';
  const title = input.value.trim();
  if (!title) return;

  try {
    const r = await fetch(`${API}/tasks`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title })
    });
    if (!r.ok) {
      const err = await r.json().catch(() => ({}));
      throw new Error(err.error || 'Ошибка сервера');
    }
    input.value = '';
    await loadTasks();
    await loadHealth();
  } catch (e) {
    msg.textContent = e.message;
  }
});

loadHealth();
loadTasks();
