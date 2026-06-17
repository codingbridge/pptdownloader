<?php
//require_once 'session_init.php';
//check_login();

$num   = $_POST['num'] ?? '';
//$token = $_POST['token'] ?? '';

if ($num === '' /* || $token === '' */) {
    http_response_code(400);
    echo "INVALID_REQUEST";
    exit;
}

// $lockFile = 'lock.json'; 
// if (!file_exists($lockFile)) {
//     echo "NO_LOCK";
//     exit;
// }

// $lock = json_decode(file_get_contents($lockFile), true);

// 🔐 双重校验：token + session_id
// if (
//     $lock['token'] !== $token ||
//     $lock['session_id'] !== session_id()
// ) {
//     http_response_code(403);
//     echo "LOCK_MISMATCH";
//     exit;
// }

/* ===========================
   真正的控制动作写在这里
   =========================== */

file_put_contents('displaynum.txt', $num);

// Log to history - Clear if not from today
$historyFile = 'history.json';
if (file_exists($historyFile) && date('Y-m-d', filemtime($historyFile)) !== date('Y-m-d')) {
    file_put_contents($historyFile, json_encode([]));
}

$history = file_exists($historyFile) ? json_decode(file_get_contents($historyFile), true) : [];
if (!is_array($history)) $history = [];
array_unshift($history, ['num' => $num, 'time' => date('H:i:s')]);
$history = array_slice($history, 0, 10); // Keep last 10
file_put_contents($historyFile, json_encode($history));

echo "OK";
?>