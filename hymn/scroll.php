<?php
//require_once 'session_init.php';
//check_login();

$direction = $_POST['direction'] ?? '';
//$token = $_POST['token'] ?? '';

// Only clearing the scroll doesn't require a token if it's an internal call,
// but for now let's make it so only the controller can send.
if ($direction === '') {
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

// if ($lock['token'] !== $token || $lock['session_id'] !== session_id()) {
//     http_response_code(403);
//     echo "LOCK_MISMATCH";
//     exit;
// }

$cmd = [
    'cmd' => $direction,
    'id' => round(microtime(true) * 1000)
];

file_put_contents('scroll.txt', json_encode($cmd));
echo "OK";
?>