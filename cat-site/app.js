const lock = document.getElementById('lock');
const proto = document.getElementById('proto');
const loc = document.getElementById('loc');

proto.textContent = location.protocol;
loc.textContent = location.href;

if (location.protocol === 'https:') {
  lock.textContent = '🔒 HTTPS — защищённое соединение';
  lock.classList.add('ok');
} else {
  lock.textContent = '⚠ HTTP — не защищено';
  lock.classList.add('warn');
}