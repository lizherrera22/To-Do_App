const timers = {}; // store timers by todoId

function formatTime(ms) {
  const hours = Math.floor(ms / (1000 * 60 * 60));
  const minutes = Math.floor((ms % (1000 * 60 * 60)) / (1000 * 60));
  const seconds = Math.floor((ms % (1000 * 60)) / 1000);
  return `${hours}h ${minutes}m ${seconds}s`;
}

function updateDisplay(todoId) {
  const timer = timers[todoId];
  if (!timer) return;

  const currentTime = Date.now();
  const totalElapsedTime = timer.isRunning
    ? timer.elapsedTime + (currentTime - timer.startTime)
    : timer.elapsedTime;

  document.getElementById(`timer-${todoId}`).textContent = formatTime(totalElapsedTime);
}

function startTimer(todoId) {
  if (!timers[todoId]) {
    timers[todoId] = { startTime: 0, elapsedTime: 0, interval: null, isRunning: false };
  }

  const timer = timers[todoId];
  if (!timer.isRunning) {
    timer.isRunning = true;
    timer.startTime = Date.now();

    if (!timer.interval) {
      timer.interval = setInterval(() => updateDisplay(todoId), 200);
    }
    document.getElementById(`timer-${todoId}`).style.visibility = "visible";
    document.getElementById(`start-${todoId}`).style.display = "none";
    document.getElementById(`resume-${todoId}`).style.display = "none";
    document.getElementById(`pause-${todoId}`).style.display = "inline";
    document.getElementById(`stop-${todoId}`).style.display = "inline";
  }
}

function pauseTimer(todoId) {
  const timer = timers[todoId];
  if (timer && timer.isRunning) {
    timer.isRunning = false;
    timer.elapsedTime += Date.now() - timer.startTime;
    clearInterval(timer.interval);
    timer.interval = null;

    document.getElementById(`timer-${todoId}`).textContent = `(paused - ${formatTime(timer.elapsedTime)})`;
    document.getElementById(`pause-${todoId}`).style.display = "none";
    document.getElementById(`stop-${todoId}`).style.display = "none";
    document.getElementById(`resume-${todoId}`).style.display = "inline";
  }
}

function stopTimer(todoId) {
  const timer = timers[todoId];
  if (timer) {
    clearInterval(timer.interval);
    timers[todoId] = { startTime: 0, elapsedTime: 0, interval: null, isRunning: false };
  }

  document.getElementById(`timer-${todoId}`).style.visibility = "hidden";
  document.getElementById(`start-${todoId}`).style.display = "inline";
  document.getElementById(`pause-${todoId}`).style.display = "none";
  document.getElementById(`stop-${todoId}`).style.display = "none";
  document.getElementById(`resume-${todoId}`).style.display = "none";
}
