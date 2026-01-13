// Logic for Smart Attendance System

// Admin Login Simulation
const loginForm = document.getElementById('admin-login-form');
if (loginForm) {
    loginForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const id = document.getElementById('admin-id').value;
        const pass = document.getElementById('admin-pass').value;

        if (id === 'admin' && pass === '1234') {
            document.getElementById('admin-login-sec').style.display = 'none';
            document.getElementById('admin-panel-sec').style.display = 'block';
            showPopup('Access Granted', 'success');
            loadAttendanceLog();
            loadUsersList();
            syncCameraStatus();
        } else {
            showPopup('Invalid Credentials', 'error');
        }
    });
}

function logout() {
    document.getElementById('admin-login-sec').style.display = 'block';
    document.getElementById('admin-panel-sec').style.display = 'none';
}

async function toggleCamera(status) {
    try {
        const response = await fetch('/toggle_camera', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ status })
        });
        const data = await response.json();
        if (data.status === 'success') {
            showPopup(`Camera ${status === 'start' ? 'Started' : 'Stopped'}`, 'info');
            syncCameraStatus();
        }
    } catch (error) {
        showPopup('Failed to control camera', 'error');
    }
}

async function syncCameraStatus() {
    const startBtn = document.getElementById('start-cam-btn');
    const stopBtn = document.getElementById('stop-cam-btn');
    if (!startBtn || !stopBtn) return;

    try {
        const res = await fetch('/get_camera_status');
        const data = await res.json();
        if (data.camera_active) {
            startBtn.classList.add('btn-primary');
            startBtn.style.opacity = '1';
            stopBtn.style.opacity = '0.5';
        } else {
            startBtn.classList.remove('btn-primary');
            startBtn.style.opacity = '0.5';
            stopBtn.style.opacity = '1';
        }
    } catch (e) {
        console.error('Sync failed', e);
    }
}

async function loadUsersList() {
    const list = document.getElementById('users-list');
    if (!list) return;

    try {
        const res = await fetch('/list_users');
        const data = await res.json();
        list.innerHTML = '';
        data.users.forEach(user => {
            const item = document.createElement('div');
            item.className = 'user-item';
            item.innerHTML = `
                <span>${user}</span>
                <button class="remove-btn" onclick="removeUser('${user}')">Remove</button>
            `;
            list.appendChild(item);
        });
        document.getElementById('total-users').innerText = data.users.length;
    } catch (e) {
        console.error('Failed to load users', e);
    }
}

async function removeUser(name) {
    if (!confirm(`Are you sure you want to remove ${name}?`)) return;
    try {
        const res = await fetch('/remove_user', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name })
        });
        const data = await res.json();
        if (data.status === 'success') {
            showPopup(data.message, 'success');
            loadUsersList();
        } else {
            showPopup(data.message, 'error');
        }
    } catch (e) {
        showPopup('Connection error', 'error');
    }
}

// Add User Form
const addUserForm = document.getElementById('add-user-form');
if (addUserForm) {
    addUserForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(addUserForm);

        try {
            const response = await fetch('/add_user', {
                method: 'POST',
                body: formData
            });
            const data = await response.json();

            if (data.status === 'success') {
                showPopup(data.message, 'success');
                addUserForm.reset();
                loadUsersList();
            } else {
                showPopup(data.message, 'error');
            }
        } catch (error) {
            showPopup('Failed to connect to server', 'error');
        }
    });
}

// Attendance Logic
let lastAttendanceCount = 0;

async function loadAttendanceLog() {
    const tableBody = document.getElementById('attendance-log-body');
    const recentList = document.getElementById('recent-list');

    try {
        const response = await fetch('/get_attendance');
        const data = await response.json();

        if (tableBody) {
            tableBody.innerHTML = '';
            data.reverse().forEach(entry => {
                const row = `
                    <tr>
                        <td>${entry.Name}</td>
                        <td>${entry.Date}</td>
                        <td>${entry.Time}</td>
                        <td style="color: #00ff88;">Present</td>
                    </tr>
                `;
                tableBody.innerHTML += row;
            });

            document.getElementById('attendance-count').innerText = data.length;
        }

        if (recentList) {
            recentList.innerHTML = '';
            data.slice(0, 5).forEach(entry => {
                const item = `
                    <div style="padding: 0.8rem; border-bottom: 1px solid rgba(255,255,255,0.05); font-size: 0.9rem;">
                        <span style="color: var(--primary); font-weight: 600;">${entry.Name}</span>
                        <br><span style="color: var(--text-dim); font-size: 0.8rem;">${entry.Time} | ${entry.Date}</span>
                    </div>
                `;
                recentList.innerHTML += item;
            });
        }

    } catch (error) {
        console.error('Error fetching attendance:', error);
    }
}

function showPopup(message, type, duration = 3000) {
    const popup = document.getElementById('popup');
    popup.innerText = message;
    popup.className = `popup active popup-${type}`;

    setTimeout(() => {
        popup.className = 'popup';
    }, duration);
}

function playBeep() {
    const sound = document.getElementById('beep-sound');
    if (sound) {
        sound.play().catch(e => {
            console.log('Audio file play failed, using synthesizer fallback...');
            synthesizeBeep();
        });
    } else {
        synthesizeBeep();
    }
}

function synthesizeBeep() {
    try {
        const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        const oscillator = audioCtx.createOscillator();
        const gainNode = audioCtx.createGain();

        oscillator.type = 'sine';
        oscillator.frequency.setValueAtTime(880, audioCtx.currentTime);
        gainNode.gain.setValueAtTime(0.5, audioCtx.currentTime);

        oscillator.connect(gainNode);
        gainNode.connect(audioCtx.destination);

        oscillator.start();
        gainNode.gain.exponentialRampToValueAtTime(0.00001, audioCtx.currentTime + 0.6);
        oscillator.stop(audioCtx.currentTime + 0.6);
    } catch (e) {
        console.log('Web Audio API not supported');
    }
}

// Status Polling for Popups
async function checkStatus() {
    try {
        const res = await fetch('/get_status');
        const data = await res.json();

        const card = document.getElementById('user-camera-card');

        if (data.name) {
            if (data.status === 'SUCCESS') {
                showPopup(`student attendance mark`, 'success', 8000);
                playBeep();

                if (card) {
                    card.classList.add('pulse-success');
                    setTimeout(() => card.classList.remove('pulse-success'), 3000);
                }
            } else if (data.status === 'ALREADY') {
                // USER REQUEST: Show "you alrdy presnt" if coming again
                showPopup(`${data.name}: you alrdy presnt`, 'info', 3000);

                if (card) {
                    card.classList.add('pulse-already');
                    setTimeout(() => card.classList.remove('pulse-already'), 2000);
                }
            }
        }
    } catch (e) {
        console.error('Status check failed', e);
    }
}

// Clock Logic
function updateClock() {
    const clockEl = document.getElementById('digital-clock');
    const dateEl = document.getElementById('digital-date');
    if (!clockEl || !dateEl) return;

    const now = new Date();
    clockEl.innerText = now.toLocaleTimeString([], { hour12: false });

    const options = { weekday: 'long', year: 'numeric', month: 'short', day: 'numeric' };
    dateEl.innerText = now.toLocaleDateString('en-US', options);
}

// Polling intervals
setInterval(checkStatus, 1000);
setInterval(updateClock, 1000);
updateClock();

if (document.getElementById('admin-panel-sec') || document.getElementById('video-feed')) {
    setInterval(loadAttendanceLog, 3000);
}

function refreshAttendance() {
    loadAttendanceLog();
    loadUsersList();
    syncCameraStatus();
    showPopup('Data Refreshed', 'info');
}

async function clearAttendance() {
    if (!confirm('This will wipe today\'s logs. Proceed?')) return;
    try {
        const res = await fetch('/clear_attendance', { method: 'POST' });
        const data = await res.json();
        showPopup(data.message, 'info');
        loadAttendanceLog();
    } catch (e) {
        showPopup('Action failed', 'error');
    }
}

function downloadCSV() {
    window.location.href = '/download_attendance';
}

// Initial load
loadAttendanceLog();
